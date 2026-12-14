import re
import time
from agent import run_agent
from investigator import investigate_order

# Answer key: investigator text -> label
LABELS = {
    "No problem - already delivered": "NO_PROBLEM",
    "Supplier delay - product out of stock": "SUPPLIER_DELAY",
    "Courier delay - shipment stuck": "COURIER_DELAY",
    "Delivery failed - address problem": "ADDRESS_PROBLEM",
    "Warehouse delay - in stock but not shipped": "WAREHOUSE_DELAY",
    "Order not found": "NOT_FOUND",
}

# Messy complaints that never reveal the cause
TESTS = [
    (1041, "Hi, checking on order 1041. Did my mouse arrive? Thanks"),
    (1042, "My laptop order 1042 still hasn't arrived and I'm very frustrated!"),
    (1043, "Order 1043 should be here by now. My monitor is late. Where is it?"),
    (1044, "Waiting on headphones, order 1044. Tracking looks wrong to me?!"),
    (1045, "Order 1045, 3 mice. Nothing has happened for days. Please help."),
]


def ask_with_retry(complaint, tries=3):
    """Free tier can hit limits, so wait and retry instead of crashing."""
    for _ in range(tries):
        try:
            return run_agent(complaint)
        except Exception as e:
            print("  error:", str(e)[:80], "-> waiting 30s")
            time.sleep(30)
    return ""


passed = 0
for order_id, complaint in TESTS:
    expected = LABELS[investigate_order(order_id)["root_cause"]]
    text = ask_with_retry(complaint)
    found = re.findall(r"ROOT_CAUSE:\s*([A-Z_]+)", text)
    got = found[-1] if found else "NO_LABEL"
    ok = got == expected
    passed += ok
    print(f"{order_id}: expected={expected} got={got} -> "
          f"{'PASS' if ok else 'FAIL'}\n")
    time.sleep(5)                      # gentle pace for the free tier

print(f"Score: {passed}/{len(TESTS)}")