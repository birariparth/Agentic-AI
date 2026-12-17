import streamlit as st
from langchain_groq import ChatGroq
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

st.title("Query Generator")

llm = ChatGroq(model = 'openai/gpt-oss-120b', temperature = 0)

uploaded_files = st.file_uploader("Choose CSV files", type=["csv"], accept_multiple_files=True)

if uploaded_files:
    dfs = {f.name: pd.read_csv(f) for f in uploaded_files}
    st.success(f"{len(dfs)} file(s) uploaded successfully!")

    schema = "\n".join(f"- {name}: {list(df.columns)}" for name, df in dfs.items())

    columns = list(df.columns)

    question = st.text_input("Enter Question")

    prompt = '''I want you to act as a computer enginner as data analyst using pandas queries.First understand the question
    and then through file name access the file required columns and then Give 
    me a Query for the question provided by user for a Excel file. Write the python code to get answer of following question.
    question:{}
    Dataframe variable name is df.
    database columns: {}.
    Output format: You must give output as a executable python code directly and only the query no other stuff. Store it in a variable
    Result.'''.format(question,columns)

if st.button("Get Answer") and question:
    response = llm.invoke(prompt)
    st.write(response.content)
    exec(response.content)
    st.write("Answer is:"+str(Result))

