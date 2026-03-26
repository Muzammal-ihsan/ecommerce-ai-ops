from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from agents.supervisor import run_supervisor
import uvicorn
import os

load_dotenv()

app = FastAPI(
    title="Ecommerce AI Ops API",
    description="Multi-agent AI system for ecommerce customer support",
    version="1.0.0"
)

# Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request/Response Models ────────────────────────────────────────────
class QueryRequest(BaseModel):
    customer_email: str
    query: str
    order_number: str = None


class QueryResponse(BaseModel):
    customer_email: str
    query: str
    intent: str
    response: str
    requires_human: bool
    status: str


# ── Routes ─────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "ecommerce-ai-ops",
        "version": "1.0.0",
        "agents": ["supervisor", "order_agent", "product_agent", "human_escalation"]
    }


@app.post("/query", response_model=QueryResponse)
async def handle_query(request: QueryRequest):
    try:
        result = run_supervisor(
            query=request.query,
            customer_email=request.customer_email,
            order_number=request.order_number
        )

        return QueryResponse(
            customer_email=request.customer_email,
            query=request.query,
            intent=result["intent"],
            response=result["response"],
            requires_human=result["requires_human"],
            status="resolved" if not result["requires_human"] else "escalated"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/orders/{order_number}")
async def get_order(order_number: str):
    try:
        from tools.order_tools import get_order_status
        result = get_order_status(order_number)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/customers/{email}/orders")
async def get_customer_orders(email: str):
    try:
        from tools.order_tools import get_customer_orders
        result = get_customer_orders(email)
        return {"customer_email": email, "orders": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/orders/{order_number}/return-eligibility")
async def check_return(order_number: str):
    try:
        from tools.order_tools import check_return_eligibility
        result = check_return_eligibility(order_number)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)