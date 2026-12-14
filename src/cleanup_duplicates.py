import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "company.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

pending = conn.execute(
    "SELECT request_id, product_id FROM purchase_requests "
    "WHERE status = 'PENDING_APPROVAL' ORDER BY request_id"
).fetchall()

kept = {}          # product_id -> the oldest request, which we keep
cancelled = []
for row in pending:
    pid = row["product_id"]
    if pid not in kept:
        kept[pid] = row["request_id"]
    else:
        conn.execute(
            "UPDATE purchase_requests SET status = 'CANCELLED_DUPLICATE' "
            "WHERE request_id = ?", (row["request_id"],))
        conn.execute(
            "INSERT INTO audit_log (timestamp, actor, action, details, outcome) "
            "VALUES (?,?,?,?,?)",
            (datetime.now().isoformat(timespec="seconds"), "manager",
             "cancel_duplicate",
             f"request={row['request_id']} kept={kept[pid]}",
             "CANCELLED_DUPLICATE"))
        cancelled.append(row["request_id"])

conn.commit()
conn.close()
print("Kept:", kept)
print("Cancelled duplicates:", cancelled)