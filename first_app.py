import io
import markdown
import streamlit as st
import os
from langchain_groq import ChatGroq
from xhtml2pdf import pisa
llm = ChatGroq(model = 'openai/gpt-oss-120b', temperature = 1, api_key= os.getenv("GROQ_API_KEY"))

def md_to_pdf(md_text):
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    html = f"""
    <html><head><style>
        body {{ font-family: Arial; font-size: 11pt; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #444; padding: 4px; }}
        th {{ background-color: #eee; }}
    </style></head><body>{body}</body></html>"""
    buf = io.BytesIO()
    result = pisa.CreatePDF(html, dest=buf)
    return None if result.err else buf.getvalue()

st.title("AI Powered Notes")
print("Hi")
Year = st.text_input("Enter Year")
Branch = st.text_input("Enter Branch")
Subject = st.text_input("Enter Subject")
Topic = st.text_input("Enter Topic")
prompt = '''Consider the given year branch subject and topic, give notes based upon it in PDF file. Give it in structured format with tables and bullet points, explainations. Site references you took at the end of the PDF. Cover all the topics.
year: {} branch: {} subject: {} topic: {}'''.format(Year, Branch, Subject, Topic)

if st.button('Extract PDF'):
    response = llm.invoke(prompt)
    st.session_state["notes"] = response.content
    st.session_state["pdf"] = md_to_pdf(response.content)

if st.session_state.get("pdf"):
    st.markdown(st.session_state["notes"])
    st.download_button("Download PDF", data=st.session_state["pdf"], file_name="notes.pdf", mime="application/pdf")   