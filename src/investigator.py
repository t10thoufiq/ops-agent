from tools import get_order_details, get_shipment_status


def result(order_id, root_cause, action, escalate):
    return {"order_id": order_id, "root_cause": root_cause,
            "action": action, "escalate": escalate}


def investigate_order(order_id: int) -> dict:
    order = get_order_details(order_id)
    if "error" in order:
        return result(order_id, "Order not found",
                      "Ask customer to confirm the order number", True)

    if order["status"] == "Delivered":
        return result(order_id, "No problem - already delivered",
                      "Confirm delivery with the customer", False)

    shipment = get_shipment_status(order_id)

    if "error" in shipment:  # no shipment row exists
        if order["stock_quantity"] == 0:
            return result(order_id, "Supplier delay - product out of stock",
                          "Procurement should contact the supplier", True)
        return result(order_id, "Warehouse delay - in stock but not shipped",
                      "Warehouse should dispatch the order", True)

    status = shipment["status"].lower()
    if "address" in status:
        return result(order_id, "Delivery failed - address problem",
                      "Contact customer to confirm the address", True)
    if "delayed" in status:
        return result(order_id, "Courier delay - shipment stuck",
                      "Contact courier and update customer", False)

    return result(order_id, "Unknown shipment status",
                  "Human review needed", True)


if __name__ == "__main__":
    for oid in [1041, 1042, 1043, 1044, 1045, 9999]:
        r = investigate_order(oid)
        print(oid, "->", r["root_cause"], "| escalate:", r["escalate"])