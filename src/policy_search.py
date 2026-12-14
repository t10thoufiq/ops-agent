import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBED_MODEL = "gemini-embedding-001"

CHROMA_DIR = Path(__file__).resolve().parent.parent / "data" / "chroma"
_collection = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_collection("policies")


def search_policy(question: str) -> dict:
    """Search the company support policies. Use this before saying what a
    customer is entitled to (refunds, credits, re-delivery, deadlines).
    Input: a short question about the policy."""
    try:
        result = _client.models.embed_content(
            model=EMBED_MODEL,
            contents=question,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
        )
        found = _collection.query(
            query_embeddings=[result.embeddings[0].values], n_results=2
        )
    except Exception as e:
        return {"error": f"Policy search failed: {str(e)[:100]}"}

    docs, metas = found["documents"][0], found["metadatas"][0]
    return {"results": [{"policy": m["title"], "text": d}
                        for d, m in zip(docs, metas)]}


if __name__ == "__main__":
    print(search_policy("What do we offer when a supplier delay is long?"))