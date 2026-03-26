import psycopg2
from dotenv import load_dotenv
import os
import json

load_dotenv()

def get_db_connection():
    conn = psycopg2.connect(
        host="127.0.0.1",
        port=5433,
        database="ecommerce_ai",
        user="postgres",
        password="postgres"
    )
    return conn


def get_order_status(order_number: str) -> dict:
    """Fetch order details from database by order number"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.order_number, o.status, o.total_amount, o.items,
                   o.created_at, c.name, c.email
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            WHERE o.order_number = %s
        """, (order_number,))

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if not row:
            return {"error": f"Order {order_number} not found"}

        return {
            "order_number": row[0],
            "status": row[1],
            "total_amount": float(row[2]),
            "items": row[3],
            "created_at": str(row[4]),
            "customer_name": row[5],
            "customer_email": row[6]
        }

    except Exception as e:
        return {"error": str(e)}


def get_customer_orders(customer_email: str) -> list:
    """Fetch all orders for a customer"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.order_number, o.status, o.total_amount, o.created_at
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            WHERE c.email = %s
            ORDER BY o.created_at DESC
        """, (customer_email,))

        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            return []

        return [
            {
                "order_number": row[0],
                "status": row[1],
                "total_amount": float(row[2]),
                "created_at": str(row[3])
            }
            for row in rows
        ]

    except Exception as e:
        return [{"error": str(e)}]


def check_return_eligibility(order_number: str) -> dict:
    """Check if order is eligible for return based on policy"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT status, created_at, items, total_amount
            FROM orders
            WHERE order_number = %s
        """, (order_number,))

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if not row:
            return {"eligible": False, "reason": "Order not found"}

        status = row[0]
        created_at = row[1]
        items = row[2]

        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        order_date = created_at.replace(tzinfo=timezone.utc)
        days_since_order = (now - order_date).days

        if status not in ["delivered", "shipped"]:
            return {
                "eligible": False,
                "reason": f"Order status is '{status}'. Only delivered or shipped orders can be returned."
            }

        if days_since_order > 7:
            return {
                "eligible": False,
                "reason": f"Return window expired. Order placed {days_since_order} days ago. Return allowed within 7 days only."
            }

        return {
            "eligible": True,
            "reason": f"Order is eligible for return. Placed {days_since_order} days ago.",
            "order_number": order_number,
            "days_remaining": 7 - days_since_order
        }

    except Exception as e:
        return {"eligible": False, "reason": str(e)}


def update_order_status(order_number: str, new_status: str) -> dict:
    """Update order status in database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE orders
            SET status = %s, updated_at = NOW()
            WHERE order_number = %s
            RETURNING order_number, status
        """, (new_status, order_number))

        row = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()

        if not row:
            return {"error": "Order not found"}

        return {"order_number": row[0], "new_status": row[1], "updated": True}

    except Exception as e:
        return {"error": str(e)}


def create_support_ticket(customer_email: str, order_number: str, query: str, intent: str) -> dict:
    """Create a support ticket in database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get customer id
        cursor.execute("SELECT id FROM customers WHERE email = %s", (customer_email,))
        customer = cursor.fetchone()
        if not customer:
            return {"error": "Customer not found"}

        # Get order id if provided
        order_id = None
        if order_number:
            cursor.execute("SELECT id FROM orders WHERE order_number = %s", (order_number,))
            order = cursor.fetchone()
            if order:
                order_id = order[0]

        cursor.execute("""
            INSERT INTO support_tickets (customer_id, order_id, query, intent, status)
            VALUES (%s, %s, %s, %s, 'open')
            RETURNING id
        """, (customer[0], order_id, query, intent))

        ticket_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()

        return {"ticket_id": ticket_id, "status": "created", "message": "Support ticket created successfully"}

    except Exception as e:
        return {"error": str(e)}