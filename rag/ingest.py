from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from dotenv import load_dotenv
import os

load_dotenv()

def load_documents():
    docs = []

    # Load products
    with open("data/products.txt", "r", encoding="utf-8") as f:
        products_text = f.read()

    # Split each product block separately
    product_blocks = products_text.strip().split("\n\n")
    for block in product_blocks:
        if block.strip():
            docs.append(Document(
                page_content=block.strip(),
                metadata={"source": "products", "type": "product_info"}
            ))

    # Load policies
    with open("data/policies.txt", "r", encoding="utf-8") as f:
        policies_text = f.read()

    policy_blocks = policies_text.strip().split("\n\n")
    for block in policy_blocks:
        if block.strip():
            docs.append(Document(
                page_content=block.strip(),
                metadata={"source": "policies", "type": "policy_info"}
            ))

    return docs


def build_vectorstore():
    print("Loading documents...")
    docs = load_documents()
    print(f"Loaded {len(docs)} document chunks")

    print("Creating embeddings...")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    print("Building FAISS vector store...")
    vectorstore = FAISS.from_documents(docs, embeddings)

    # Save to disk
    vectorstore.save_local("rag/vectorstore")
    print("Vector store saved to rag/vectorstore")

    return vectorstore


def load_vectorstore():
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = FAISS.load_local(
        "rag/vectorstore",
        embeddings,
        allow_dangerous_deserialization=True
    )
    return vectorstore


if __name__ == "__main__":
    build_vectorstore()