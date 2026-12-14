import sqlite3
import sys
from tools import DB_PATH
from actions import approve_request


def list_pending():
    """Show every request waiting for a manager."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT * FROM purchase_requests WHERE status = 'PENDING_APPROVAL'"
    ).fetchall()
    conn.close()
    if not rows:
        print("No pending requests.")
    for r in rows:
        print(r)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        list_pending()
    elif len(sys.argv) == 3 and sys.argv[1] == "approve":
        print(approve_request(int(sys.argv[2]), "manager"))
    else:
        print("Usage:  python src\\manager.py   |   "
              "python src\\manager.py approve <request_id>")