# 💬 Chat with Your Database (Text-to-SQL Assistant)

Ask questions about a database in plain English. An LLM writes the SQL, a safety layer validates it, and the app shows the result as a table, a chart, and a short summary.

**Live demo:** https://chat-with-your-database-j7uposat9r7hme4envx9c9.streamlit.app

## Features
- Natural language → SQL using the Groq LLM API
- Safety layer: SELECT-only validation, single-statement check, and a read-only database connection
- Self-correction: if a query fails, the error is sent back to the model for one retry
- Automatic chart selection and AI-written summary
- Evaluation script that checks generated SQL results against expected results
- Out-of-scope detection: questions the database can't answer return a clear message instead of a made-up query

## Tech Stack
Python, SQLite, Pandas, Streamlit, Plotly, Groq API, sqlparse

## How it works
Question → prompt (schema + rules + examples) → LLM generates SQL → validator → read-only execution → table, chart, summary

## Run locally
```
pip install -r requirements.txt
python data/create_db.py
streamlit run app.py
```
Create a `.env` file with `LLM_API_KEY=your_key` and `LLM_MODEL=model_name`.

## Evaluation
`python evaluation/run_eval.py` runs 10 questions and checks that the result contains the expected values (extra columns allowed). First run: 6/10. After adding prompt rules (return only requested columns, apply the cancelled-order exclusion to revenue only) and clarifying two ambiguous test questions: 10/10.

## Limitations
- Small benchmark (10 questions) written by me, so it is not a general accuracy claim
- Works on one SQLite database; the prompt contains schema-specific business rules
- Depends on a free-tier LLM API with rate limits