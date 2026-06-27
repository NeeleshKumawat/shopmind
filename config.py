import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent

GROQ_API_KEY      = os.getenv("GROQ_API_KEY")
GROQ_MODEL        = "openai/gpt-oss-120b" # "llama-3.3-70b-versatile"
DATABASE_URL      = os.getenv("DATABASE_URL")
VECTOR_COLLECTION = "shopmind_docs"
EMBED_MODEL       = "all-MiniLM-L6-v2"
DOCS_DIR          = BASE_DIR / "docs"
CHUNK_SIZE        = 500
CHUNK_OVERLAP     = 50
TOP_K             = 4