import sqlite3
from pathlib import Path

# Where the database file will be saved: ops-agent/data/company.db
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "company.db"

conn = sqlite3.connect(DB_PATH)   # creates the file if missing
cur = conn.cursor()               # the "pen" we use to run SQL

# 1. Create tables (drop old ones first so we can re-run safely)
cur.executescript("""
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS suppliers;

CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY,
    name TEXT, email TEXT, avg_delivery_days INTEGER
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT, price REAL, stock_quantity INTEGER,
    supplier_id INTEGER REFERENCES suppliers(supplier_id)
);
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT, email TEXT
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER, order_date TEXT, status TEXT
);
CREATE TABLE shipments (
    shipment_id INTEGER PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id),
    courier TEXT, tracking_number TEXT,
    expected_delivery TEXT, status TEXT, last_update TEXT
);
""")

# 2. Insert sample data
cur.executemany("INSERT INTO suppliers VALUES (?,?,?,?)", [
    (1, "TechSource Ltd", "sales@techsource.example", 14),
    (2, "GadgetWorld Supply", "orders@gadgetworld.example", 5),
])
cur.executemany("INSERT INTO products VALUES (?,?,?,?,?)", [
    (1, "UltraBook 14 Laptop", 899.00, 0, 1),
    (2, "Wireless Mouse M200", 19.99, 150, 2),
    (3, "27-inch 4K Monitor", 329.00, 12, 1),
    (4, "Noise-Cancelling Headphones", 149.00, 40, 2),
])
cur.executemany("INSERT INTO customers VALUES (?,?,?)", [
    (1, "Aisha Khan", "aisha@example.com"),
    (2, "Omar Hassan", "omar@example.com"),
    (3, "Sara Ali", "sara@example.com"),
    (4, "Daniel Lee", "daniel@example.com"),
    (5, "Maria Gomez", "maria@example.com"),
])
cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", [
    (1041, 1, 2, 1, "2026-11-25", "Delivered"),
    (1042, 2, 1, 1, "2026-11-22", "Backordered"),
    (1043, 3, 3, 1, "2026-11-26", "Shipped"),
    (1044, 4, 4, 2, "2026-11-27", "Shipped"),
    (1045, 5, 2, 3, "2026-12-01", "Processing"),
])
cur.executemany("INSERT INTO shipments VALUES (?,?,?,?,?,?,?)", [
    (1, 1041, "SwiftCourier", "SC100041", "2026-11-29", "Delivered", "2026-11-29"),
    (2, 1043, "SwiftCourier", "SC100043", "2026-12-02", "Delayed - stuck at regional hub", "2026-12-01"),
    (3, 1044, "FastTrack Express", "FT200044", "2026-12-03", "Delivery failed - address not found", "2026-12-04"),
])

conn.commit()   # save changes to the file

# 3. Check the result
for table in ["suppliers", "products", "customers", "orders", "shipments"]:
    count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {count} rows")

# 4. Test a link between tables (this is what the agent will do later)
row = cur.execute("""
    SELECT o.order_id, c.name, p.name, p.stock_quantity, o.status
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p ON o.product_id = p.product_id
    WHERE o.order_id = 1042
""").fetchone()
print("Order 1042 ->", row)

conn.close()
