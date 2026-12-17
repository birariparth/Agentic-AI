import streamlit as st
from langchain_groq import ChatGroq
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

llm2 = ChatGroq(model='openai/gpt-oss-120b', temperature=0, api_key="")

folder_path = st.text_input("Enter folder path containing CSV files")

dataframes = {}
columns = {}

if folder_path and os.path.isdir(folder_path):
    for file in os.listdir(folder_path):
        if file.endswith(".csv"):
            df = pd.read_csv(os.path.join(folder_path, file))
            dataframes[file] = df
            columns[file] = list(df.columns)

    st.success("CSV files loaded successfully!")

question = st.text_input('Ask Question')
prompt2 = '''I will provide list of filenames and the question whose answer will be there in one of the file, you have to tell
me in which file (filename) the answer would be.
Question:{}
list of file names:{}'''.format(question,columns)

st.title("QUERY GENERATOR")

if st.button("Get Answer") and dataframes and question:
    response = llm2.invoke(prompt)
    file = response.content.strip()
    st.write("Selected file:", file)

    if file in dataframes:
        st.write(dataframes[file])
    else:
        st.error("The model returned an invalid file name.")
