import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBED_MODEL = "gemini-embedding-001"

ROOT = Path(__file__).resolve().parent.parent
POLICY_FILE = ROOT / "data" / "policies" / "company_policies.md"
CHROMA_DIR = ROOT / "data" / "chroma"

# 1. Read the file and split at each "## " heading
text = POLICY_FILE.read_text(encoding="utf-8")
sections = re.split(r"\n(?=## )", text)
chunks = [s.strip() for s in sections if s.strip().startswith("## ")]
titles = [c.splitlines()[0].replace("## ", "") for c in chunks]
print(f"Found {len(chunks)} chunks:", titles)

# 2. Turn each chunk into numbers (embeddings)
response = client.models.embed_content(
    model=EMBED_MODEL,
    contents=chunks,
    config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
)
vectors = [e.values for e in response.embeddings]
print("Numbers per chunk:", len(vectors[0]))

# 3. Store in ChromaDB (rebuild from scratch so re-running is safe)
db = chromadb.PersistentClient(path=str(CHROMA_DIR))
try:
    db.delete_collection("policies")
except Exception:
    pass
collection = db.create_collection("policies")
collection.add(
    ids=[f"policy_{i}" for i in range(len(chunks))],
    documents=chunks,
    embeddings=vectors,
    metadatas=[{"title": t} for t in titles],
)

print("Indexed", collection.count(), "chunks into", CHROMA_DIR)