import re
import sqlparse

FORBIDDEN = {"insert", "update", "delete", "drop", "alter", "create",
             "attach", "detach", "pragma", "truncate", "replace", "vacuum"}


def validate_sql(sql):
    if not sql or not sql.strip():
        return False, "Empty query."
    statements = [s for s in sqlparse.parse(sql) if str(s).strip()]
    if len(statements) != 1:
        return False, "Only one statement is allowed."
    if statements[0].get_type() != "SELECT":
        return False, "Only SELECT queries are allowed."
    words = set(re.findall(r"[a-z_]+", sql.lower()))
    bad = words & FORBIDDEN
    if bad:
        return False, "Forbidden keyword(s): " + ", ".join(sorted(bad))
    return True, "OK"
