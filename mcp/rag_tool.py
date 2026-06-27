import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_postgres.vectorstores import PGVector

from config import DATABASE_URL, EMBED_MODEL, VECTOR_COLLECTION, TOP_K


def get_retriever():
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    vectorstore = PGVector(
        collection_name=VECTOR_COLLECTION,
        embeddings=embeddings,
        connection=DATABASE_URL,
    )

    # Retriever banao vectorstore se
    retriever = vectorstore.as_retriever(
        search_type="similarity",   # similarity based search
        search_kwargs={"k": TOP_K}  # top 4 chunks
    )

    return retriever


def rag_search(query: str) -> str:
    """
    Search policy documents, FAQs, shipping, warranty, coupon guides.
    Use this for any question about policies, rules, or general information.
    """
    try:
        retriever = get_retriever()

        # Retriever se docs fetch karo
        docs = retriever.invoke(query)

        if not docs:
            return "No relevant documents found."

        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            results.append(f"[{i}] Source: {source}\n{doc.page_content}")

        return "\n\n".join(results)

    except Exception as e:
        return f"RAG search error: {str(e)}"