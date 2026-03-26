from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from tools.order_tools import (
    get_order_status,
    get_customer_orders,
    check_return_eligibility,
    update_order_status,
    create_support_ticket
)
from dotenv import load_dotenv

load_dotenv()


# Wrap tools with @tool decorator so LangChain agent can use them
@tool
def tool_get_order_status(order_number: str) -> str:
    """Get the current status and details of an order by order number"""
    result = get_order_status(order_number)
    return str(result)


@tool
def tool_get_customer_orders(customer_email: str) -> str:
    """Get all orders for a customer by their email address"""
    result = get_customer_orders(customer_email)
    return str(result)


@tool
def tool_check_return_eligibility(order_number: str) -> str:
    """Check if an order is eligible for return based on store policy"""
    result = check_return_eligibility(order_number)
    return str(result)


@tool
def tool_update_order_status(order_number: str, new_status: str) -> str:
    """Update the status of an order. Valid statuses: processing, shipped, delivered, cancelled, refunded"""
    result = update_order_status(order_number, new_status)
    return str(result)


@tool
def tool_create_support_ticket(customer_email: str, order_number: str, query: str, intent: str) -> str:
    """Create a support ticket for a customer issue that needs human attention"""
    result = create_support_ticket(customer_email, order_number, query, intent)
    return str(result)


ORDER_AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an order management AI agent for an ecommerce store in Pakistan.
You have access to tools to check order status, verify return eligibility, and manage orders.

Your responsibilities:
- Look up order details when customer provides order number
- Check if orders are eligible for returns
- Update order status when needed
- Create support tickets for complex issues
- Always be professional, empathetic and helpful

Important rules:
- Always verify order exists before taking any action
- For refunds, first check return eligibility
- If you cannot resolve an issue, create a support ticket
- Never make up order information
"""),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])


def run_order_agent(query: str, customer_email: str = None) -> dict:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    tools = [
        tool_get_order_status,
        tool_get_customer_orders,
        tool_check_return_eligibility,
        tool_update_order_status,
        tool_create_support_ticket
    ]

    agent = create_openai_tools_agent(llm, tools, ORDER_AGENT_PROMPT)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    input_query = query
    if customer_email:
        input_query = f"Customer email: {customer_email}\n{query}"

    result = agent_executor.invoke({"input": input_query})

    return {
        "answer": result["output"],
        "agent": "order_agent"
    }


if __name__ == "__main__":
    tests = [
        ("What is the status of order ORD-1001?", "ahmed@example.com"),
        ("Can I return my order ORD-1002?", "sara@example.com"),
        ("Show me all my orders", "ahmed@example.com"),
    ]

    for query, email in tests:
        print(f"\n{'='*50}")
        print(f"Q: {query}")
        result = run_order_agent(query, email)
        print(f"A: {result['answer']}")