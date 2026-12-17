import streamlit as st
import os
from langchain_groq import ChatGroq

llm = ChatGroq(model = 'openai/gpt-oss-120b', temperature = 1, api_key=os.getenv("GROQ_API_KEY"))

st.title("Technical Interview Questions Generator")
print("Hi")
