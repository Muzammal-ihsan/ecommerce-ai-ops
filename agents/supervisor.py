from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# ── State ──────────────────────────────────────────────────────────────
class AgentState(TypedDict):
    query: str
    customer_email: str
    order_number: str
    intent: str
    agent_response: str
    requires_human: bool


# ── Intent Classifier ──────────────────────────────────────────────────
def classify_intent(query: str) -> str:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an intent classifier for an ecommerce support system.
Classify the customer query into exactly one of these intents:

- order_inquiry     → questions about order status, tracking, delivery
- return_request    → wants to return, refund, or exchange an item
- product_question  → questions about products, prices, availability, specs
- policy_question   → questions about shipping, return, payment, warranty policies
- human_escalation  → angry customer, complex issue, or explicit request for human

Reply with ONLY the intent label, nothing else."""),
        ("human", "{query}")
    ])

    chain = prompt | llm
    result = chain.invoke({"query": query})
    return result.content.strip()


# ── Supervisor Node ────────────────────────────────────────────────────
def supervisor_node(state: AgentState) -> AgentState:
    print(f"\n[Supervisor] Classifying query: {state['query']}")
    intent = classify_intent(state["query"])
    print(f"[Supervisor] Intent detected: {intent}")
    return {**state, "intent": intent}


# ── Router ─────────────────────────────────────────────────────────────
def route_query(state: AgentState) -> Literal["order_agent", "product_agent", "human_escalation"]:
    intent = state["intent"]

    if intent in ["order_inquiry", "return_request"]:
        return "order_agent"
    elif intent in ["product_question", "policy_question"]:
        return "product_agent"
    else:
        return "human_escalation"


# ── Order Agent Node ───────────────────────────────────────────────────
def order_agent_node(state: AgentState) -> AgentState:
    from agents.order_agent import run_order_agent
    print(f"[Order Agent] Handling query...")
    result = run_order_agent(state["query"], state.get("customer_email"))
    return {**state, "agent_response": result["answer"], "requires_human": False}


# ── Product RAG Agent Node ─────────────────────────────────────────────
def product_agent_node(state: AgentState) -> AgentState:
    from agents.product_rag_agent import run_product_agent
    print(f"[Product Agent] Handling query...")
    result = run_product_agent(state["query"])
    return {**state, "agent_response": result["answer"], "requires_human": False}


# ── Human Escalation Node ──────────────────────────────────────────────
def human_escalation_node(state: AgentState) -> AgentState:
    print(f"[Escalation] Routing to human agent...")
    response = (
        "I understand your concern and I want to make sure you get the best help possible. "
        "I'm connecting you with a human support agent who will assist you shortly. "
        "Your request has been flagged as high priority. "
        "Expected wait time: 5-10 minutes."
    )
    return {**state, "agent_response": response, "requires_human": True}


# ── Build LangGraph ────────────────────────────────────────────────────
def build_supervisor_graph():
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("order_agent", order_agent_node)
    graph.add_node("product_agent", product_agent_node)
    graph.add_node("human_escalation", human_escalation_node)

    # Entry point
    graph.set_entry_point("supervisor")

    # Conditional routing from supervisor
    graph.add_conditional_edges(
        "supervisor",
        route_query,
        {
            "order_agent": "order_agent",
            "product_agent": "product_agent",
            "human_escalation": "human_escalation"
        }
    )

    # All agents go to END after responding
    graph.add_edge("order_agent", END)
    graph.add_edge("product_agent", END)
    graph.add_edge("human_escalation", END)

    return graph.compile()


# ── Run Function ───────────────────────────────────────────────────────
def run_supervisor(query: str, customer_email: str = None, order_number: str = None) -> dict:
    app = build_supervisor_graph()

    initial_state = AgentState(
        query=query,
        customer_email=customer_email or "",
        order_number=order_number or "",
        intent="",
        agent_response="",
        requires_human=False
    )

    result = app.invoke(initial_state)

    return {
        "query": result["query"],
        "intent": result["intent"],
        "response": result["agent_response"],
        "requires_human": result["requires_human"],
        "agent_used": result["intent"]
    }


# ── Test ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_cases = [
        {
            "query": "What is the status of my order ORD-1001?",
            "customer_email": "ahmed@example.com"
        },
        {
            "query": "Do you have wireless earbuds under 4000 PKR?",
            "customer_email": "sara@example.com"
        },
        {
            "query": "What is your return policy?",
            "customer_email": "ahmed@example.com"
        },
        {
            "query": "Can I return order ORD-1002?",
            "customer_email": "sara@example.com"
        },
        {
            "query": "I am very angry, your product is completely broken and nobody is helping me!",
            "customer_email": "sara@example.com"
        }
    ]

    for test in test_cases:
        print(f"\n{'='*60}")
        print(f"QUERY: {test['query']}")
        result = run_supervisor(test["query"], test["customer_email"])
        print(f"INTENT: {result['intent']}")
        print(f"REQUIRES HUMAN: {result['requires_human']}")
        print(f"RESPONSE: {result['response']}")