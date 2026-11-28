import os
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Model name can change over time. If you get a "model not found" error,
# check Groq's docs for a current model and set LLM_MODEL in your .env file.
MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")


def _get_api_key():
    key = os.getenv("LLM_API_KEY")
    if key:
        return key
    try:  # for Streamlit Cloud deployment
        import streamlit as st
        return st.secrets["LLM_API_KEY"]
    except Exception:
        return None


_client = None


def _get_client():
    global _client
    if _client is None:
        key = _get_api_key()
        if not key:
            raise RuntimeError("LLM_API_KEY not found. Add it to your .env file.")
        _client = Groq(api_key=key)
    return _client


SYSTEM_PROMPT = """You are an expert SQLite data analyst.
Given a database schema and a question, return ONLY one SQLite SELECT query.
No explanation. No markdown. No comments.

Rules:
- Use only tables and columns that exist in the schema.
- Join tables using the foreign keys.
- Dates are TEXT in YYYY-MM-DD format. Use strftime('%Y-%m', order_date) for months and strftime('%Y', order_date) for years.
- Revenue = SUM(order_items.quantity * products.price).
- Exclude orders with status 'Cancelled' from revenue unless the question asks otherwise.
- Order statuses are: 'Delivered', 'Cancelled', 'Returned'.
- Data covers orders from 2024-06 to 2025-11.
- Give columns clear aliases (for example total_revenue, order_count).
- Add LIMIT 100 unless the question asks for all rows.
- If the question cannot be answered from this database (for example it is about flights or weather), return exactly: SELECT 'This question cannot be answered from this database' AS message
- Return only the columns the question asks for. Do not add extra columns.
- Exclude Cancelled orders only for revenue questions. For counts and quantities, include all orders unless the question says otherwise.

Examples:
Question: How many customers are in each city?
SQL: SELECT city, COUNT(*) AS customer_count FROM customers GROUP BY city ORDER BY customer_count DESC

Question: Top 3 products by revenue
SQL: SELECT p.product_name, SUM(oi.quantity * p.price) AS total_revenue FROM order_items oi JOIN products p ON oi.product_id = p.product_id JOIN orders o ON oi.order_id = o.order_id WHERE o.status != 'Cancelled' GROUP BY p.product_name ORDER BY total_revenue DESC LIMIT 3
"""


def ask_llm(system, user, max_tokens=300):
    kwargs = dict(
        model=MODEL,
        temperature=0,
        max_completion_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    # Qwen on Groq is a reasoning model: turn reasoning off so it does not
    # use up the small output-token budget of the free tier.
    if "qwen" in MODEL.lower():
        kwargs["extra_body"] = {"reasoning_effort": "none"}
    response = _get_client().chat.completions.create(**kwargs)
    return (response.choices[0].message.content or "").strip()


def clean_sql(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = re.sub(r"```(?:sql)?", "", text, flags=re.IGNORECASE).strip()
    if text.upper().startswith("SQL:"):
        text = text[4:].strip()
    return text


def generate_sql(question, schema, error=None, prev_sql=None):
    prompt = f"Schema:\n{schema}\n\nQuestion: {question}"
    if error:
        prompt += (f"\n\nYour previous SQL failed.\nSQL: {prev_sql}\n"
                   f"Error: {error}\nReturn a corrected SQL query.")
    return clean_sql(ask_llm(SYSTEM_PROMPT, prompt, max_tokens=350))


def summarize(question, df):
    prompt = (f"Question: {question}\n\nResult table:\n{df.head(20).to_string(index=False)}\n\n"
              "Answer the question in 2 short sentences. Use only the numbers shown above.")
    return ask_llm("You are a concise data analyst.", prompt, max_tokens=150)