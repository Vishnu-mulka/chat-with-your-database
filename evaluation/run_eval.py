import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline import answer
from src.db import run_query

# (question, correct SQL)
TESTS = [
    ("How many customers are in each city?",
     "SELECT city, COUNT(*) FROM customers GROUP BY city"),
    ("How many orders were cancelled?",
     "SELECT COUNT(*) FROM orders WHERE status = 'Cancelled'"),
    ("How many products are in each category?",
     "SELECT category, COUNT(*) FROM products GROUP BY category"),
    ("What is the total number of orders?",
     "SELECT COUNT(*) FROM orders"),
    ("What is the most expensive product?",
     "SELECT product_name FROM products ORDER BY price DESC LIMIT 1"),
    ("Total revenue per category excluding cancelled orders",
     "SELECT p.category, SUM(oi.quantity * p.price) FROM order_items oi "
     "JOIN products p ON oi.product_id = p.product_id "
     "JOIN orders o ON oi.order_id = o.order_id "
     "WHERE o.status != 'Cancelled' GROUP BY p.category"),
    ("Which city has the most customers?",
     "SELECT city FROM customers GROUP BY city ORDER BY COUNT(*) DESC LIMIT 1"),
    ("Number of orders for each status",
     "SELECT status, COUNT(*) FROM orders GROUP BY status"),
    ("Which 3 customer IDs have the most orders?",
     "SELECT customer_id FROM orders GROUP BY customer_id ORDER BY COUNT(*) DESC, customer_id LIMIT 3"),
    ("Total quantity sold for each product (all orders)",
     "SELECT p.product_name, SUM(oi.quantity) FROM order_items oi "
     "JOIN products p ON oi.product_id = p.product_id GROUP BY p.product_name"),
]


def norm(v):
    return str(round(v, 2)) if isinstance(v, float) else str(v)


def rows_of(df):
    return [set(norm(v) for v in row) for row in df.itertuples(index=False, name=None)]


def matches(df, gold):
    """Pass if the result has the same number of rows and every expected row's
    values appear in a distinct result row. Extra columns are allowed
    (for example an added count column), column names and row order are ignored."""
    if df is None or len(df) != len(gold):
        return False
    model_rows = rows_of(df)
    used = set()
    for g in rows_of(gold):
        for i, m in enumerate(model_rows):
            if i not in used and g <= m:
                used.add(i)
                break
        else:
            return False
    return True


correct = 0
for question, gold_sql in TESTS:
    try:
        sql, df, err = answer(question)
        gold = run_query(gold_sql)
        if matches(df, gold):
            correct += 1
            print("PASS:", question)
        else:
            print("FAIL:", question)
            print("   model SQL:", sql)
            if err:
                print("   error:", err)
    except Exception as e:
        print("ERROR:", question, "-", e)

print(f"\nAccuracy: {correct}/{len(TESTS)} = {correct / len(TESTS):.0%}")