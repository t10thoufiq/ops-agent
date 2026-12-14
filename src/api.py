import logging
import os
import re
import secrets
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from actions import approve_request
from multi_agent import run_multi

load_dotenv()
APP_API_KEY = os.getenv("APP_API_KEY", "")
MANAGER_API_KEY = os.getenv("MANAGER_API_KEY", "")
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "company.db"
log = logging.getLogger("uvicorn.error")

app = FastAPI(title="Ops Agent API")


class Complaint(BaseModel):
    text: str = Field(min_length=5, max_length=1000)


def check_secret(provided: str, expected: str):
    """Fail closed: with no key configured, every request is refused."""
    ok = bool(expected) and secrets.compare_digest(
        provided.encode(), expected.encode())
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/investigate")
def investigate(complaint: Complaint, x_api_key: str = Header(default="")):
    check_secret(x_api_key, APP_API_KEY)
    try:
        answer = run_multi(complaint.text)
    except Exception:
        log.exception("Agent failed")   # real reason goes to the terminal only
        raise HTTPException(status_code=503,
                            detail="The agent is unavailable. Try again.")
    found = re.findall(r"ROOT_CAUSE:\s*([A-Z_]+)", answer)
    return {"root_cause": found[-1] if found else "NO_LABEL",
            "answer": answer}


@app.get("/pending")
def pending(x_manager_key: str = Header(default="")):
    check_secret(x_manager_key, MANAGER_API_KEY)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT r.request_id, p.name AS product, r.quantity, "
        "r.estimated_cost, r.reason, r.created_at "
        "FROM purchase_requests r JOIN products p "
        "ON r.product_id = p.product_id "
        "WHERE r.status = 'PENDING_APPROVAL' ORDER BY r.request_id"
    ).fetchall()
    conn.close()
    return {"pending": [dict(r) for r in rows]}


@app.post("/approve/{request_id}")
def approve(request_id: int, x_manager_key: str = Header(default="")):
    check_secret(x_manager_key, MANAGER_API_KEY)
    result = approve_request(request_id, "manager")
    if "error" in result:
        raise HTTPException(status_code=409, detail=result["error"])
    return result