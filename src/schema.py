import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "ecommerce.db")


def get_schema(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = [row[0] for row in cur.fetchall()]

    lines = []
    for t in tables:
        cur.execute(f"PRAGMA table_info({t})")
        cols = ", ".join(f"{c[1]} ({c[2]})" for c in cur.fetchall())
        lines.append(f"Table {t}: {cols}")
        cur.execute(f"PRAGMA foreign_key_list({t})")
        for fk in cur.fetchall():
            lines.append(f"  Foreign key: {t}.{fk[3]} -> {fk[2]}.{fk[4]}")
    conn.close()
    return "\n".join(lines)


if __name__ == "__main__":
    print(get_schema())
