import random
import sqlite3
from datetime import date, timedelta

DB_PATH = "shop.db"
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}

SCHEMA = """
CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);
CREATE TABLE orders(id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER, order_date TEXT);
"""


def create_db(path=DB_PATH):
    random.seed(1)
    names = ["Asha", "Ravi", "Meena", "Imran", "Divya", "John", "Priya", "Karan"]
    cities = ["Mumbai", "Pune", "Delhi", "Chennai"]
    products = [("Laptop", "Electronics", 55000), ("Phone", "Electronics", 20000),
                ("Desk", "Furniture", 7000), ("Chair", "Furniture", 3500),
                ("Notebook", "Stationery", 60)]
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers(name, city) VALUES (?,?)",
                     [(n, random.choice(cities)) for n in names])
    conn.executemany("INSERT INTO products(name, category, price) VALUES (?,?,?)", products)
    conn.executemany(
        "INSERT INTO orders(customer_id, product_id, quantity, order_date) VALUES (?,?,?,?)",
        [(random.randint(1, 8), random.randint(1, 5), random.randint(1, 4),
          str(date(2026, 1, 1) + timedelta(days=random.randint(0, 364))))
         for _ in range(100)])
    conn.commit()
    conn.close()


def get_schema(path=DB_PATH):
    conn = sqlite3.connect(path)
    rows = conn.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    conn.close()
    return "\n".join(r[0] for r in rows)


def _authorize(action, *_):
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def run_query(sql, path=DB_PATH, limit=200):
    """Run one read-only query. SQLite itself blocks anything but reading."""
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.set_authorizer(_authorize)
    try:
        cur = conn.execute(sql)
        if cur.description is None:
            raise ValueError("That was not a query.")
        return [c[0] for c in cur.description], cur.fetchmany(limit)
    finally:
        conn.close()
