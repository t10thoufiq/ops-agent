import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Models to try, cheapest and fastest first (names from your list)
candidates = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
]

for name in candidates:
    try:
        reply = client.models.generate_content(
            model=name,
            contents="Say hello in one short sentence for a retail operations team.",
        )
        print("WORKS:", name)
        print("Reply:", reply.text)
        break                                  # stop at the first success
    except Exception as e:
        print("FAILED:", name, "->", str(e)[:120])