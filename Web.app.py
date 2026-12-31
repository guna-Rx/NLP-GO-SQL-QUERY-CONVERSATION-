import os

import pandas as pd
import streamlit as st

from chat import ask
from database import DB_PATH, create_db, get_schema

st.set_page_config(page_title="Ask your shop data")
if not os.path.exists(DB_PATH):
    create_db()
state = st.session_state
state.setdefault("history", [])
state.setdefault("turns", [])

st.title("Ask your shop data")
with st.sidebar:
    st.subheader("Tables")
    st.code(get_schema(), language="sql")
    if st.button("Clear chat"):
        state.history, state.turns = [], []

question = st.chat_input("e.g. Top 3 customers by spend")
if question:
    try:
        with st.spinner("Finding the answer"):
            sql, columns, rows = ask(question, state.history)
        state.turns.append((question, sql, pd.DataFrame(rows, columns=columns)))
    except Exception as error:
        st.error(f"Could not answer. Try rephrasing. Details: {error}")

for i, (q, sql, table) in enumerate(state.turns):
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        st.code(sql, language="sql")
        st.dataframe(table, hide_index=True)
        st.download_button("Download CSV", table.to_csv(index=False),
                           f"result_{i + 1}.csv", key=f"csv{i}")
