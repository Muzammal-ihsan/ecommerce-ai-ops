import streamlit as st
import requests
import json
from datetime import datetime

# ── Page Config ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ecommerce AI Support",
    page_icon="🛍️",
    layout="wide"
)

# ── Custom CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stApp { max-width: 1200px; margin: 0 auto; }

    .chat-message-user {
        background: #007bff;
        color: white;
        padding: 12px 16px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 70%;
        margin-left: auto;
        text-align: right;
    }

    .chat-message-ai {
        background: white;
        color: #333;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 70%;
        border: 1px solid #e0e0e0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    .intent-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: bold;
        margin-bottom: 6px;
    }

    .badge-order { background: #fff3cd; color: #856404; }
    .badge-product { background: #d1ecf1; color: #0c5460; }
    .badge-policy { background: #d4edda; color: #155724; }
    .badge-escalated { background: #f8d7da; color: #721c24; }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    .status-resolved { color: #28a745; font-weight: bold; }
    .status-escalated { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)


# ── Session State ──────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "resolved_count" not in st.session_state:
    st.session_state.resolved_count = 0
if "escalated_count" not in st.session_state:
    st.session_state.escalated_count = 0
if "intent_counts" not in st.session_state:
    st.session_state.intent_counts = {}


# ── Helper ─────────────────────────────────────────────────────────────
def call_ai_api(customer_email, query, order_number=None):
    try:
        payload = {
            "customer_email": customer_email,
            "query": query,
            "order_number": order_number or ""
        }
        response = requests.post(
            "http://localhost:8000/query",
            json=payload,
            timeout=60
        )
        return response.json()
    except Exception as e:
        return {"error": str(e)}


def get_badge_class(intent):
    if "order" in intent or "return" in intent:
        return "badge-order"
    elif "product" in intent:
        return "badge-product"
    elif "policy" in intent:
        return "badge-policy"
    else:
        return "badge-escalated"


# ── Header ─────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    st.title("🛍️ Ecommerce AI Operations Center")
    st.caption("Multi-Agent AI System — Powered by LangGraph + LangChain")

with col2:
    api_status = "🟢 Online"
    try:
        r = requests.get("http://localhost:8000/health", timeout=3)
        if r.status_code != 200:
            api_status = "🔴 Offline"
    except:
        api_status = "🔴 Offline"
    st.metric("API Status", api_status)

st.divider()

# ── Layout ─────────────────────────────────────────────────────────────
left_col, right_col = st.columns([2, 1])

# ── Left: Chat Interface ───────────────────────────────────────────────
with left_col:
    st.subheader("💬 Customer Support Chat")

    # Customer Info
    with st.expander("👤 Customer Details", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            customer_email = st.text_input(
                "Customer Email",
                value="ahmed@example.com",
                placeholder="customer@example.com"
            )
        with c2:
            order_number = st.text_input(
                "Order Number (optional)",
                placeholder="ORD-1001"
            )

    # Chat History
    chat_container = st.container(height=420)
    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            <div style='text-align:center; color:#999; padding:40px;'>
                👋 Start by typing a customer query below
            </div>
            """, unsafe_allow_html=True)

        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class='chat-message-user'>
                    {msg['content']}
                    <div style='font-size:10px; opacity:0.7; margin-top:4px;'>{msg['time']}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                badge_class = get_badge_class(msg.get('intent', ''))
                status_class = "status-escalated" if msg.get('requires_human') else "status-resolved"
                status_text = "🔴 Escalated" if msg.get('requires_human') else "🟢 Resolved"

                st.markdown(f"""
                <div class='chat-message-ai'>
                    <span class='intent-badge {badge_class}'>{msg.get('intent', 'unknown').upper()}</span>
                    <span class='{status_class}' style='font-size:11px; margin-left:8px;'>{status_text}</span>
                    <div style='margin-top:6px;'>{msg['content']}</div>
                    <div style='font-size:10px; color:#999; margin-top:4px;'>{msg['time']}</div>
                </div>
                """, unsafe_allow_html=True)

    # Input
    with st.form("chat_form", clear_on_submit=True):
        f1, f2 = st.columns([4, 1])
        with f1:
            user_input = st.text_input(
                "Type customer query",
                placeholder="e.g. What is the status of my order?",
                label_visibility="collapsed"
            )
        with f2:
            submitted = st.form_submit_button("Send 🚀", use_container_width=True)

    if submitted and user_input:
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "time": datetime.now().strftime("%H:%M")
        })

        # Call API
        with st.spinner("AI agents processing..."):
            result = call_ai_api(customer_email, user_input, order_number)

        if "error" in result:
            st.error(f"API Error: {result['error']}")
        else:
            # Add AI message
            st.session_state.messages.append({
                "role": "ai",
                "content": result["response"],
                "intent": result["intent"],
                "requires_human": result["requires_human"],
                "time": datetime.now().strftime("%H:%M")
            })

            # Update stats
            st.session_state.total_queries += 1
            if result["requires_human"]:
                st.session_state.escalated_count += 1
            else:
                st.session_state.resolved_count += 1

            intent = result["intent"]
            st.session_state.intent_counts[intent] = \
                st.session_state.intent_counts.get(intent, 0) + 1

        st.rerun()

    # Quick test buttons
    st.markdown("**Quick Tests:**")
    qc1, qc2, qc3, qc4 = st.columns(4)

    quick_tests = [
        ("📦 Order Status", "What is the status of my order ORD-1001?"),
        ("↩️ Return", "Can I return my order ORD-1002?"),
        ("🎧 Product", "Do you have wireless earbuds under 4000 PKR?"),
        ("😡 Escalate", "I am very angry, nobody is helping me!"),
    ]

    for col, (label, query) in zip([qc1, qc2, qc3, qc4], quick_tests):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.messages.append({
                    "role": "user",
                    "content": query,
                    "time": datetime.now().strftime("%H:%M")
                })
                with st.spinner("Processing..."):
                    result = call_ai_api(customer_email, query, order_number)

                if "error" not in result:
                    st.session_state.messages.append({
                        "role": "ai",
                        "content": result["response"],
                        "intent": result["intent"],
                        "requires_human": result["requires_human"],
                        "time": datetime.now().strftime("%H:%M")
                    })
                    st.session_state.total_queries += 1
                    if result["requires_human"]:
                        st.session_state.escalated_count += 1
                    else:
                        st.session_state.resolved_count += 1
                    intent = result["intent"]
                    st.session_state.intent_counts[intent] = \
                        st.session_state.intent_counts.get(intent, 0) + 1
                st.rerun()


# ── Right: Analytics Panel ─────────────────────────────────────────────
with right_col:
    st.subheader("📊 Live Analytics")

    # Metrics
    st.markdown(f"""
    <div class='metric-card'>
        <div style='font-size:36px; font-weight:bold; color:#007bff;'>
            {st.session_state.total_queries}
        </div>
        <div style='color:#666;'>Total Queries</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    m1, m2 = st.columns(2)
    with m1:
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size:28px; font-weight:bold; color:#28a745;'>
                {st.session_state.resolved_count}
            </div>
            <div style='color:#666; font-size:12px;'>Resolved</div>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size:28px; font-weight:bold; color:#dc3545;'>
                {st.session_state.escalated_count}
            </div>
            <div style='color:#666; font-size:12px;'>Escalated</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Resolution rate
    if st.session_state.total_queries > 0:
        rate = int((st.session_state.resolved_count / st.session_state.total_queries) * 100)
        st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size:28px; font-weight:bold; color:#6f42c1;'>{rate}%</div>
            <div style='color:#666; font-size:12px;'>AI Resolution Rate</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # Intent breakdown
    if st.session_state.intent_counts:
        st.markdown("**Intent Breakdown**")
        for intent, count in st.session_state.intent_counts.items():
            st.markdown(f"""
            <div style='display:flex; justify-content:space-between;
                        padding:6px 10px; background:white;
                        border-radius:8px; margin:4px 0;
                        border:1px solid #e0e0e0;'>
                <span style='font-size:13px;'>{intent.replace('_', ' ').title()}</span>
                <span style='font-weight:bold; color:#007bff;'>{count}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Clear chat
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_queries = 0
        st.session_state.resolved_count = 0
        st.session_state.escalated_count = 0
        st.session_state.intent_counts = {}
        st.rerun()

    # System info
    st.markdown("**System Info**")
    st.markdown("""
    <div style='background:white; padding:12px; border-radius:8px;
                border:1px solid #e0e0e0; font-size:12px; color:#555;'>
        🧠 <b>Supervisor</b>: LangGraph<br>
        📦 <b>Order Agent</b>: Tool Calling<br>
        🔍 <b>RAG Agent</b>: FAISS + LangChain<br>
        🗄️ <b>Database</b>: PostgreSQL<br>
        ⚡ <b>Automation</b>: n8n<br>
        🚀 <b>API</b>: FastAPI
    </div>
    """, unsafe_allow_html=True)