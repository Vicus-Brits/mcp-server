"""Run this once to create a sample SQLite database with test data."""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "sample.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ── Customers ────────────────────────────────────────────────
cur.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    city        TEXT,
    created_at  TEXT DEFAULT (datetime('now'))
)
""")

customers = [
    ("Alice",   "Johnson",  "alice@example.com",    "New York"),
    ("Bob",     "Smith",    "bob@example.com",      "London"),
    ("Charlie", "Brown",    "charlie@example.com",  "Paris"),
    ("Diana",   "Prince",   "diana@example.com",    "Berlin"),
    ("Eve",     "Davis",    "eve@example.com",      "Tokyo"),
    ("Frank",   "Miller",   "frank@example.com",    "Sydney"),
    ("Grace",   "Lee",      "grace@example.com",    "Toronto"),
    ("Hank",    "Wilson",   "hank@example.com",     "Cape Town"),
    ("Ivy",     "Chen",     "ivy@example.com",      "Singapore"),
    ("Jack",    "Taylor",   "jack@example.com",     "Dublin"),
]
cur.executemany(
    "INSERT OR IGNORE INTO customers (first_name, last_name, email, city) VALUES (?,?,?,?)",
    customers,
)

# ── Products ─────────────────────────────────────────────────
cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    category    TEXT NOT NULL,
    price       REAL NOT NULL,
    stock       INTEGER DEFAULT 0
)
""")

products = [
    ("Laptop",          "Electronics",  999.99,  45),
    ("Wireless Mouse",  "Electronics",  29.99,   200),
    ("Standing Desk",   "Furniture",    549.00,  30),
    ("Mechanical Keyboard", "Electronics", 89.99, 150),
    ("Monitor 27\"",    "Electronics",  349.99,  60),
    ("Office Chair",    "Furniture",    299.00,  40),
    ("USB-C Hub",       "Accessories",  49.99,   300),
    ("Webcam HD",       "Electronics",  79.99,   120),
    ("Desk Lamp",       "Accessories",  34.99,   90),
    ("Notebook Pack",   "Stationery",   12.99,   500),
]
cur.executemany(
    "INSERT OR IGNORE INTO products (name, category, price, stock) VALUES (?,?,?,?)",
    products,
)

# ── Orders ───────────────────────────────────────────────────
cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   INTEGER NOT NULL REFERENCES customers(id),
    order_date    TEXT DEFAULT (datetime('now')),
    status        TEXT CHECK(status IN ('pending','shipped','delivered','cancelled')) DEFAULT 'pending',
    total_amount  REAL NOT NULL
)
""")

orders = [
    (1, "2026-01-15 10:30:00", "delivered",  1029.98),
    (2, "2026-01-20 14:00:00", "delivered",  549.00),
    (3, "2026-02-01 09:15:00", "shipped",    89.99),
    (1, "2026-02-10 16:45:00", "shipped",    349.99),
    (5, "2026-02-14 11:00:00", "pending",    79.99),
    (4, "2026-02-20 08:30:00", "delivered",  329.98),
    (7, "2026-03-01 13:00:00", "pending",    999.99),
    (6, "2026-03-05 17:20:00", "cancelled",  34.99),
    (8, "2026-03-10 10:00:00", "pending",    62.98),
    (9, "2026-03-15 12:30:00", "shipped",    599.00),
    (10,"2026-03-18 09:00:00", "pending",    119.98),
    (3, "2026-03-20 15:00:00", "pending",    1299.98),
]
cur.executemany(
    "INSERT OR IGNORE INTO orders (customer_id, order_date, status, total_amount) VALUES (?,?,?,?)",
    orders,
)

# ── Order Items ──────────────────────────────────────────────
cur.execute("""
CREATE TABLE IF NOT EXISTS order_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER NOT NULL REFERENCES orders(id),
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL DEFAULT 1,
    unit_price  REAL NOT NULL
)
""")

order_items = [
    (1, 1, 1, 999.99),   (1, 2, 1, 29.99),
    (2, 3, 1, 549.00),
    (3, 4, 1, 89.99),
    (4, 5, 1, 349.99),
    (5, 8, 1, 79.99),
    (6, 6, 1, 299.00),   (6, 2, 1, 29.99),
    (7, 1, 1, 999.99),
    (8, 9, 1, 34.99),
    (9, 7, 1, 49.99),    (9, 10, 1, 12.99),
    (10, 3, 1, 549.00),  (10, 7, 1, 49.99),
    (11, 4, 1, 89.99),   (11, 2, 1, 29.99),
    (12, 1, 1, 999.99),  (12, 6, 1, 299.99),
]
cur.executemany(
    "INSERT OR IGNORE INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?,?,?,?)",
    order_items,
)

conn.commit()
conn.close()

print(f"Sample database created at: {DB_PATH}")
print("Tables: customers, products, orders, order_items")
