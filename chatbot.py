import streamlit as st
from langchain_groq import ChatGroq
from tools import *

st.title("My Chatbot")

uploaded_file = st.sidebar.file_uploader("Upload CSV or PDF", type=['csv', 'pdf'], accept_multiple_files=True)

if 'messages' not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg['role']):
        st.markdown(msg['content'])

question = st.chat_input('Enter Question')

if question:
    st.session_state.messages.append({'role': 'user','content': question})
    with st.chat_message('user'):
        st.markdown(question)
        
    decision = select_tool(question)     # call LLM
    answer = None

    
    if 'query_generator' in decision:
        csv_file = next((f for f in (uploaded_file or [])if f.name.lower().endswith('.csv')),None)
        if csv_file is not None:
            answer = Query_Genrator_tool(csv_file, question)
        else:
            answer = "Please upload a .csv file."

    elif 'rag_pipeline' in decision: 
        pdf_file = next((f for f in (uploaded_file or [])if f.name.lower().endswith('.pdf')),None)
        if pdf_file is not None:
             answer = Rag_pipeline_tool(uploaded_file=pdf_file, question=question)
        else:
            answer = "Please upload a .pdf file." 
    else:
        llm = ChatGroq(model='openai/gpt-oss-120b', temperature=0)
        prompt = '''Act as a Human resource agent. You are the best in your field. Ask the user to upload files and what you can do
        for him. Dont do anything other than work related to HR department. If user askes random questions kindly tell him to come
        back on track and stick to HR related questions and upload files if needed.'''
        messages = [{"role": "system", "content": prompt}] + st.session_state.messages
        answer = llm.invoke(messages).content

    st.session_state.messages.append({'role': 'assistant','content': answer})
    with st.chat_message('assistant'):
        st.markdown(answer)
