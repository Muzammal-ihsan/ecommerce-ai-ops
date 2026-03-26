CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_number VARCHAR(100) UNIQUE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    total_amount DECIMAL(10,2),
    items JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS support_tickets (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_id INTEGER REFERENCES orders(id),
    query TEXT NOT NULL,
    intent VARCHAR(100),
    status VARCHAR(50) DEFAULT 'open',
    agent_response TEXT,
    sentiment VARCHAR(50),
    requires_human BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255),
    description TEXT,
    category VARCHAR(100),
    price DECIMAL(10,2),
    stock_quantity INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO customers (email, name, phone) VALUES
('ahmed@example.com', 'Ahmed Khan', '+92-300-1234567'),
('sara@example.com', 'Sara Ali', '+92-321-9876543');

INSERT INTO orders (customer_id, order_number, status, total_amount, items) VALUES
(1, 'ORD-1001', 'delivered', 4500.00, '[{"sku": "SHOE-001", "qty": 1, "price": 4500}]'),
(2, 'ORD-1002', 'shipped', 2200.00, '[{"sku": "BAG-005", "qty": 2, "price": 1100}]');

INSERT INTO products (sku, name, description, category, price, stock_quantity) VALUES
('SHOE-001', 'Running Shoes Pro', 'Lightweight running shoes with air cushion', 'Footwear', 4500.00, 50),
('BAG-005', 'Leather Tote Bag', 'Premium leather tote bag for daily use', 'Bags', 1100.00, 30),
('WATCH-012', 'Smart Watch Series 3', 'Fitness tracker with heart rate monitor', 'Electronics', 8900.00, 15);