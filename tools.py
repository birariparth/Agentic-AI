from langchain_groq import ChatGroq
import pandas as pd
from PyPDF2 import PdfReader
from dotenv import load_dotenv
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re
load_dotenv()


def Query_Genrator_tool(uploaded_file, question):
    llm = ChatGroq(model='openai/gpt-oss-120b', temperature=0)
    uploaded_file.seek(0)
    df = pd.read_csv(uploaded_file)
    columns = list(df.columns)

    prompt = '''I want you to act as a computer engineer and data analyst using pandas.
    Give me python code to answer the following question about a dataframe.
    question: {}
    Dataframe variable name is df.
    columns: {}
    Output format: only executable python code, no explanation, no markdown.
    Store the final answer in a variable named result.'''.format(question, columns)

    response = llm.invoke(prompt)
    code = re.sub(r"```(?:python)?", "", response.content).replace("```", "").strip()

    namespace = {'df': df, 'pd': pd}
    exec(code, namespace)
    return namespace.get('result', 'No result variable produced')


def Rag_pipeline_tool(uploaded_file, question):
    llm = ChatGroq(model='openai/gpt-oss-120b', temperature=0)
    uploaded_file.seek(0)
    reader = PdfReader(uploaded_file)

    all_text = ''
    for page in reader.pages:
        all_text += page.extract_text() or ''

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_text(all_text)

    client = chromadb.Client()
    collection_name = re.sub(r'[^a-zA-Z0-9_-]', '_', uploaded_file.name)[:60]
    vectordb = client.get_or_create_collection(collection_name)
    vectordb.add(documents=chunks, ids=['c' + str(i) for i in range(len(chunks))])

    result = vectordb.query(query_texts=[question], n_results=2)
    selected_chunks = result['documents'][0]

    prompt = '''Consider the question from user and the chunks given. Use them to produce a result
    in simple english, structured neatly so anyone with basic knowledge can understand it.
    Don't use any information outside the chunks given.
    question: {}
    selected chunks: {}
    '''.format(question, selected_chunks)

    response = llm.invoke(prompt)
    return response.content

def select_tool(question):
    llm = ChatGroq(model='openai/gpt-oss-120b', temperature=0)
    prompt = '''I will give you a question, you have to tell me which tool i need to access to get the answer of the 
    above question.
    tools = ["query_generator","rag_pipeline"]
    Your answer must be "query_generator" when we must need to access database or table to get the answer.
    Your answer must be "rag_pipeline" when we need to look into text files or pdf files to generate answer.
    Strictly give answer either from "query_generator" or "rag_pipeline". Dont provide any other information.
    ONLY IF the question is related to some HR stuff then return "hr_assistant" else dont provide any other information.
    question: {}'''.format(question)
    answer = llm.invoke(prompt).content.strip().lower()

    if "query_generator" in answer or "query_genrator" in answer:
        return "query_generator"
    elif "rag_pipeline" in answer:
        return "rag_pipeline"
    else:
        return "hr_assistant"