import langchain, fastapi, groq, sqlalchemy
from dotenv import load_dotenv
import importlib.metadata
import os

load_dotenv()

print("✅ langchain   ", langchain.__version__)
print("✅ langgraph   ", importlib.metadata.version("langgraph"))
print("✅ fastapi     ", fastapi.__version__)
print("✅ groq        ", groq.__version__)
print("✅ sqlalchemy  ", sqlalchemy.__version__)

assert os.getenv("GROQ_API_KEY"), "❌ GROQ_API_KEY missing in .env"
assert os.getenv("DATABASE_URL"), "❌ DATABASE_URL missing in .env"

print("\n🎉 Step 0 complete — ready for Step 1!")