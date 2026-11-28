import sqlite3
import random
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "ecommerce.db")

random.seed(42)
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT, city TEXT, signup_date TEXT
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT, category TEXT, price REAL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER, order_date TEXT, status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER, product_id INTEGER, quantity INTEGER,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")

cities = ["Hyderabad", "Bengaluru", "Mumbai", "Delhi", "Chennai", "Pune"]
first = ["Aarav", "Diya", "Rohan", "Sneha", "Kiran", "Meera", "Arjun", "Priya", "Vikram", "Anita"]
last = ["Sharma", "Reddy", "Patel", "Iyer", "Khan", "Rao", "Das", "Nair"]
products = [
    ("Wireless Mouse", "Electronics", 799), ("Keyboard", "Electronics", 1499),
    ("Headphones", "Electronics", 2499), ("Water Bottle", "Home", 399),
    ("Desk Lamp", "Home", 999), ("Notebook Pack", "Stationery", 249),
    ("Pen Set", "Stationery", 149), ("Backpack", "Fashion", 1799),
    ("Sneakers", "Fashion", 2999), ("T-Shirt", "Fashion", 599),
]

for i in range(1, 201):
    d = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 600))
    cur.execute("INSERT INTO customers VALUES (?,?,?,?)",
                (i, f"{random.choice(first)} {random.choice(last)}",
                 random.choice(cities), d.strftime("%Y-%m-%d")))

for i, p in enumerate(products, 1):
    cur.execute("INSERT INTO products VALUES (?,?,?,?)", (i, *p))

item_id = 1
for oid in range(1, 1001):
    d = datetime(2024, 6, 1) + timedelta(days=random.randint(0, 540))
    cur.execute("INSERT INTO orders VALUES (?,?,?,?)",
                (oid, random.randint(1, 200), d.strftime("%Y-%m-%d"),
                 random.choices(["Delivered", "Cancelled", "Returned"], [80, 12, 8])[0]))
    for _ in range(random.randint(1, 3)):
        cur.execute("INSERT INTO order_items VALUES (?,?,?,?)",
                    (item_id, oid, random.randint(1, 10), random.randint(1, 4)))
        item_id += 1

conn.commit()
conn.close()
print("Database created at:", DB_PATH)
