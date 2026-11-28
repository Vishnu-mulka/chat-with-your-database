from src.schema import get_schema
from src.llm import generate_sql
from src.validator import validate_sql
from src.db import run_query


def answer(question):
    """Returns (sql, dataframe, error). One of dataframe/error is None."""
    schema = get_schema()
    sql = generate_sql(question, schema)

    for attempt in range(2):
        ok, msg = validate_sql(sql)
        if not ok:
            return sql, None, "Blocked for safety: " + msg
        try:
            return sql, run_query(sql), None
        except Exception as e:
            if attempt == 1:
                return sql, None, "Query failed: " + str(e)
            # self-correction: send the error back to the LLM once
            sql = generate_sql(question, schema, error=str(e), prev_sql=sql)
    return sql, None, "Failed to generate a valid query."


if __name__ == "__main__":
    q = input("Ask a question: ")
    sql, df, err = answer(q)
    print("\nSQL:", sql)
    print(err if err else df)
