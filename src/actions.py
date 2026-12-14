import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "company.db"

AUTO_APPROVE_LIMIT = 500.0   # USD. Above this, a manager must approve.
MAX_QUANTITY = 100           # hard cap per request


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _setup():
    conn = _connect()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS purchase_requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER, quantity INTEGER, estimated_cost REAL,
        reason TEXT, status TEXT, requested_by TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS audit_log (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT, actor TEXT, action TEXT, details TEXT, outcome TEXT
    );
    """)
    conn.commit()
    conn.close()


_setup()   # runs once when this file is imported


def _log(conn, actor, action, details, outcome):
    conn.execute(
        "INSERT INTO audit_log (timestamp, actor, action, details, outcome) "
        "VALUES (?,?,?,?,?)",
        (_now(), actor, action, details, outcome),
    )


def _refuse(conn, actor, action, details, why):
    """Log the refusal, close the connection, return a clear error."""
    _log(conn, actor, action, details, "REFUSED: " + why)
    conn.commit()
    conn.close()
    return {"error": why}


def create_purchase_request(product_id: int, quantity: int, reason: str) -> dict:
    """Ask to restock a product. This only creates a REQUEST. Requests
    above the approval limit wait for a manager. Inputs: product id,
    quantity, and a short reason."""
    conn = _connect()
    details = f"product={product_id} qty={quantity}"
    product = conn.execute(
        "SELECT name, price FROM products WHERE product_id = ?", (product_id,)
    ).fetchone()

    if product is None:
        return _refuse(conn, "ai_agent", "create_purchase_request", details,
                       "unknown product")
    if quantity < 1 or quantity > MAX_QUANTITY:
        return _refuse(conn, "ai_agent", "create_purchase_request", details,
                       f"quantity must be 1 to {MAX_QUANTITY}")

    # Duplicate guard: one open request per product
    existing = conn.execute(
        "SELECT request_id, status FROM purchase_requests "
        "WHERE product_id = ? AND status IN ('PENDING_APPROVAL','AUTO_APPROVED')",
        (product_id,),
    ).fetchone()
    if existing:
        _log(conn, "ai_agent", "create_purchase_request", details,
             f"DUPLICATE of request {existing['request_id']}")
        conn.commit()
        conn.close()
        return {"request_id": existing["request_id"],
                "status": existing["status"],
                "note": "an open request already exists for this product"}

    cost = round(quantity * product["price"], 2)
    status = "AUTO_APPROVED" if cost <= AUTO_APPROVE_LIMIT else "PENDING_APPROVAL"
    cur = conn.execute(
        "INSERT INTO purchase_requests (product_id, quantity, estimated_cost, "
        "reason, status, requested_by, created_at) VALUES (?,?,?,?,?,?,?)",
        (product_id, quantity, cost, reason, status, "ai_agent", _now()),
    )
    request_id = cur.lastrowid
    _log(conn, "ai_agent", "create_purchase_request",
         details + f" cost={cost}", status)
    conn.commit()
    conn.close()
    return {"request_id": request_id, "product": product["name"],
            "estimated_cost": cost, "status": status}


def approve_request(request_id: int, approver_role: str) -> dict:
    """FOR HUMANS ONLY. Never give this function to the AI agent."""
    conn = _connect()
    details = f"request={request_id} role={approver_role}"
    if approver_role != "manager":
        return _refuse(conn, approver_role, "approve_request", details,
                       "only a manager can approve")
    row = conn.execute(
        "SELECT status FROM purchase_requests WHERE request_id = ?",
        (request_id,),
    ).fetchone()
    if row is None:
        return _refuse(conn, approver_role, "approve_request", details,
                       "request not found")
    if row["status"] != "PENDING_APPROVAL":
        return _refuse(conn, approver_role, "approve_request", details,
                       f"request is {row['status']}, not pending")

    conn.execute(
        "UPDATE purchase_requests SET status = 'APPROVED' WHERE request_id = ?",
        (request_id,),
    )
    _log(conn, approver_role, "approve_request", details, "APPROVED")
    conn.commit()
    conn.close()
    return {"request_id": request_id, "status": "APPROVED"}


if __name__ == "__main__":
    # Safe self-test: creates or reuses requests, never approves anything
    print(create_purchase_request(1, 5, "Laptop backordered"))
    print(create_purchase_request(1, 500, "Too big"))
    print(create_purchase_request(99, 1, "Bad product"))
    print(approve_request(1, "ai_agent"))

    conn = _connect()
    print("\nAUDIT LOG (last 5):")
    for r in conn.execute("SELECT timestamp, actor, action, outcome "
                          "FROM audit_log ORDER BY log_id DESC LIMIT 5"):
        print(tuple(r))
    conn.close()