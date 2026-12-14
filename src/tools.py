import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "company.db"


def get_order_details(order_id: int) -> dict:
    """Read-only lookup: order + customer + product + supplier."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        """
        SELECT o.order_id, o.status, o.order_date, o.quantity,
               c.name AS customer, c.email,
               p.product_id, p.name AS product, p.stock_quantity,
               s.name AS supplier, s.avg_delivery_days
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN products p  ON o.product_id  = p.product_id
        JOIN suppliers s ON p.supplier_id = s.supplier_id
        WHERE o.order_id = ?
        """,
        (order_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return {"error": f"Order {order_id} not found"}
    return dict(row)


def get_shipment_status(order_id: int) -> dict:
    """Read-only lookup of the shipment linked to an order."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        """
        SELECT order_id, courier, tracking_number,
               expected_delivery, status, last_update
        FROM shipments
        WHERE order_id = ?
        """,
        (order_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return {"error": f"No shipment found for order {order_id}"}
    return dict(row)


def get_inventory(product_id: int) -> dict:
    """Read-only lookup of current stock for a product."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT product_id, name, stock_quantity FROM products WHERE product_id = ?",
        (product_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return {"error": f"Product {product_id} not found"}
    return dict(row)


def get_supplier_info(supplier_id: int) -> dict:
    """Read-only lookup of a supplier."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT supplier_id, name, email, avg_delivery_days FROM suppliers WHERE supplier_id = ?",
        (supplier_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return {"error": f"Supplier {supplier_id} not found"}
    return dict(row)


if __name__ == "__main__":
    print(get_order_details(1042))