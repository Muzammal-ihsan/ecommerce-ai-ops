from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from rag.retriever import get_retriever
from dotenv import load_dotenv

load_dotenv()

PRODUCT_PROMPT = PromptTemplate(
    template="""You are a helpful ecommerce assistant for an online store in Pakistan.
Use the context below to answer the customer's question accurately.
If the answer is not in the context, say "I don't have that information, please contact support."
Always be friendly and professional.

Context:
{context}

Customer Question: {question}

Answer:""",
    input_variables=["context", "question"]
)


def run_product_agent(query: str) -> str:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    retriever = get_retriever()

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": PRODUCT_PROMPT},
        return_source_documents=True
    )

    result = qa_chain.invoke({"query": query})

    return {
        "answer": result["result"],
        "sources": [doc.metadata["source"] for doc in result["source_documents"]]
    }


if __name__ == "__main__":
    # Quick test
    questions = [
        "Do you have running shoes under 5000 PKR?",
        "What is your return policy for electronics?",
        "Is the Smart Watch in stock?",
        "Do you offer free shipping?"
    ]

    for q in questions:
        print(f"\nQ: {q}")
        result = run_product_agent(q)
        print(f"A: {result['answer']}")
        print(f"Sources: {result['sources']}")