import streamlit as st
from src.pipeline import answer
from src.llm import summarize
from src.charts import auto_chart
from src.schema import get_schema

st.set_page_config(page_title="Chat with Your Database", page_icon="💬", layout="wide")
st.title("💬 Chat with Your Database")
st.caption("Ask questions about an e-commerce database in plain English. "
           "The AI writes the SQL, a safety check validates it, and the result is shown below.")

samples = [
    "Top 5 products by revenue",
    "Revenue by category",
    "Number of customers in each city",
    "Monthly number of orders in 2025",
]

st.write("Try a sample question:")
cols = st.columns(len(samples))
for col, s in zip(cols, samples):
    if col.button(s, use_container_width=True):
        st.session_state["question"] = s

question = st.text_input("Your question", key="question",
                         placeholder="e.g. Which city has the highest revenue?")

if question:
    try:
        with st.spinner("Thinking..."):
            sql, df, err = answer(question)

        st.subheader("Generated SQL")
        st.code(sql, language="sql")

        if err:
            st.error(err)
        elif df.empty:
            st.warning("The query ran but returned no rows.")
        else:
            st.subheader("Result")
            st.dataframe(df, use_container_width=True)

            fig = auto_chart(df)
            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)

            st.subheader("Summary")
            try:
                st.write(summarize(question, df))
            except Exception:
                st.info("Summary unavailable right now (API rate limit). The table and chart above are still correct.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")

with st.expander("View database schema"):
    st.text(get_schema())