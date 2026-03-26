# 🛍️ Ecommerce AI Operations Center

A production-grade Multi-Agent AI system for ecommerce customer support,
built with LangGraph, LangChain, FastAPI, PostgreSQL, and n8n.

---

## 🏗️ Architecture
```
Customer Query
      ↓
 [n8n Webhook]
      ↓
 [FastAPI API]
      ↓
[Supervisor Agent] ← LangGraph Orchestrator
  /      |      \
 ↓       ↓       ↓
[Order] [RAG]  [Escalation]
Agent   Agent    Agent
  ↓       ↓
PostgreSQL  FAISS
            VectorDB
```

---

## 🤖 Agents

| Agent | Responsibility |
|---|---|
| Supervisor | Classifies intent, routes to correct agent |
| Order Agent | Fetches order status, checks return eligibility |
| Product RAG Agent | Answers product and policy questions |
| Escalation Agent | Routes angry/complex queries to human |

---

## ⚙️ Tech Stack

| Layer | Tool |
|---|---|
| Orchestration | LangGraph |
| LLM | GPT-4o-mini |
| RAG | LangChain + FAISS |
| Backend | FastAPI |
| Database | PostgreSQL |
| Cache | Redis |
| Automation | n8n |
| UI | Streamlit |
| Containers | Docker |

---

## 🚀 Quick Start

### 1. Clone and setup
```bash
git clone https://github.com/yourusername/ecommerce-ai-ops
cd ecommerce-ai-ops
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
# Edit .env file
OPENAI_API_KEY=your_key_here
LANGCHAIN_API_KEY=your_key_here
```

### 3. Start services
```bash
docker-compose up -d
```

### 4. Build vector store
```bash
python rag/ingest.py
```

### 5. Start API
```bash
uvicorn api.main:app --reload --port 8000
```

### 6. Start UI
```bash
streamlit run app.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | System health check |
| POST | /query | Main AI query endpoint |
| GET | /orders/{order_number} | Get order details |
| GET | /customers/{email}/orders | Get customer orders |
| GET | /orders/{order_number}/return-eligibility | Check return eligibility |

---

## 💬 Example API Call
```json
POST /query
{
  "customer_email": "ahmed@example.com",
  "query": "What is the status of my order ORD-1001?",
  "order_number": "ORD-1001"
}

Response:
{
  "intent": "order_inquiry",
  "response": "Your order ORD-1001 has been delivered...",
  "requires_human": false,
  "status": "resolved"
}
```

---

## 📊 Capabilities

- ✅ Autonomous order status lookup
- ✅ Return eligibility checking
- ✅ Product catalog Q&A via RAG
- ✅ Store policy questions
- ✅ Angry customer escalation
- ✅ Real-time analytics dashboard
- ✅ n8n webhook automation
- ✅ Full REST API

---

## 👨‍💻 Built By

Muzammal — AI Engineer
- LangChain / LangGraph
- FastAPI / Python
- n8n Automation
- PostgreSQL / FAISS