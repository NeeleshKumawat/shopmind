import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_postgres.vectorstores import PGVector 

from config import DATABASE_URL, DOCS_DIR, EMBED_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, VECTOR_COLLECTION

def load_documents():
    print("\n📄 Loading documents...")
    docs = []
    for file in DOCS_DIR.glob("*.txt"):
        loader = TextLoader(str(file), encoding="utf-8")
        loaded = loader.load()
        for doc in loaded:
            doc.metadata["source"] = file.name
        docs.extend(loaded)
        print(f"   ✅ {file.name}")
    return docs


def chunk_documents(docs):
    print("\n✂️  Chunking documents...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(docs)
    print(f"   ✅ {len(docs)} docs → {len(chunks)} chunks")
    return chunks

def store_in_pgvector(chunks):
    print("\n🔢 Generating embeddings + storing in pgvector...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    vectorstore = PGVector.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=VECTOR_COLLECTION,
        connection=DATABASE_URL,
        pre_delete_collection=True   # fresh start every time
    )
    print(f"   ✅ {len(chunks)} chunks stored in pgvector")
    return vectorstore

def ingest():
    docs   = load_documents()
    chunks = chunk_documents(docs)
    store_in_pgvector(chunks)
    print("\n🎉 Ingest complete — vector store ready!")


if __name__ == "__main__":
    ingest()