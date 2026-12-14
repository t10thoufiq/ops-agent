import re
import secrets
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / ".env"
text = ENV.read_text(encoding="utf-8")

for name in ("APP_API_KEY", "MANAGER_API_KEY"):
    new = secrets.token_urlsafe(24)
    text, n = re.subn(rf"(?m)^{name}=.*$", lambda m: f"{name}={new}", text)
    print(name, "replaced" if n else "NOT FOUND in .env")

ENV.write_text(text, encoding="utf-8")
print("Done. New values are saved in .env and not shown here.")