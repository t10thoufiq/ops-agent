import os
from dotenv import load_dotenv
from google import genai

load_dotenv()                            # reads .env into memory
key = os.getenv("GEMINI_API_KEY")        # gets our secret key

if not key:
    raise SystemExit("Key not found. Check the .env file.")

client = genai.Client(api_key=key)       # our connection to Gemini

for m in client.models.list():           # asks Google: what models can I use?
    if "gemini" in m.name:
        print(m.name)