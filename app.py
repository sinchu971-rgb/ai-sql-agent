import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from groq import Groq

# ---------- SETUP ----------
st.title(" AI SQL Data Analyst Agent")

api_key = st.text_input("Enter Groq API Key:", type="password")
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

# ---------- PROCESS ----------
if uploaded_file and api_key:
    df = pd.read_csv(uploaded_file)
    
    # Show data first
    st.write("### Data Preview")
    st.dataframe(df.head())

    # Create SQLite DB
    conn = sqlite3.connect("data.db")
    df.to_sql("data_table", conn, if_exists="replace", index=False)

    #  NOW ask question AFTER data is shown
    query = st.text_input("Ask your question:")

    if query:
        client = Groq(api_key=api_key)

        prompt = f"""
        You are an SQL expert.
        Convert this question into SQL query.

        Table name: data_table
        Columns: {list(df.columns)}

        Question: {query}
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant", #  FIXED MODEL
            messages=[{"role": "user", "content": prompt}]
        )

        sql_query = response.choices[0].message.content.strip()

        # Remove unwanted text if present
        if "```" in sql_query:
            sql_query = sql_query.split("```")[1]
            if "sql" in sql_query:
                sql_query = sql_query.replace("sql", "").strip()

        st.write("### Generated SQL")
        st.code(sql_query)

        try:
            result = pd.read_sql_query(sql_query, conn)

            st.write("### Result")
            st.dataframe(result)

            # Plot
            if len(result.columns) >= 2:
                fig, ax = plt.subplots()
                result.plot(kind='bar', x=result.columns[0], y=result.columns[1], ax=ax)
                st.pyplot(fig)

        except Exception as e:
            st.error(f"Error: {e}")