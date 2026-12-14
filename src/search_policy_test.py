import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBED_MODEL = "gemini-embedding-001"

CHROMA_DIR = Path(__file__).resolve().parent.parent / "data" / "chroma"
collection = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_collection("policies")

# (question, which policy should come back first)
TESTS = [
    ("I want my money back for the late laptop", "Supplier delay"),
    ("Courier has not delivered my parcel for a week", "Courier delay"),
    ("Delivery driver could not find my house", "Address problems"),
    ("Why has my order not been sent out yet?", "Warehouse dispatch"),
    ("Can the assistant promise me a 50 dollar credit?", "Compensation limits"),
]

hits = 0
for question, expected in TESTS:
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=question,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    found = collection.query(
        query_embeddings=[result.embeddings[0].values], n_results=2
    )
    titles = [m["title"] for m in found["metadatas"][0]]
    ok = titles[0] == expected
    hits += ok
    print(f"{'PASS' if ok else 'FAIL'} | {question}\n     expected={expected} got={titles}")

print(f"\nRetrieval score: {hits}/{len(TESTS)}")