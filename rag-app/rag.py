"""
RAG (Retrieval-Augmented Generation) Logic
-------------------------------------------
This file handles everything behind the scenes:
1. Loading a document (PDF or TXT)
2. Splitting it into small chunks
3. Turning chunks into embeddings (numbers that represent meaning)
4. Storing embeddings in ChromaDB (a vector database)
5. Answering questions by finding relevant chunks and asking the LLM
"""

import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA

# We'll store the QA chain here once it's built, so we don't rebuild it every time
_qa_chain = None


def build_index(file_path: str):
    """
    Load a document, split it into chunks, embed them, and store in ChromaDB.
    Call this once after the user uploads a file.
    """
    global _qa_chain

    # --- Step 1: Load the document ---
    # Pick the right loader based on the file extension
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    else:
        # Assume it's a plain text file
        loader = TextLoader(file_path, encoding="utf-8")

    # .load() returns a list of Document objects (one per page for PDFs)
    documents = loader.load()

    # --- Step 2: Split into chunks ---
    # Large documents won't fit in a prompt, so we cut them into smaller pieces.
    # chunk_size=500 means each chunk is ~500 characters.
    # chunk_overlap=50 means consecutive chunks share 50 characters (helps context).
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    # --- Step 3: Embed and store in ChromaDB ---
    # OpenAIEmbeddings converts each text chunk into a list of numbers (a vector).
    # ChromaDB stores these vectors so we can search them later.
    embeddings = OpenAIEmbeddings()
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="./chroma_db",  # save to disk so it survives restarts
    )

    # --- Step 4: Build the QA chain ---
    # retriever: finds the top-k most relevant chunks for a question
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    # RetrievalQA combines retrieval + LLM answering into one chain
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    _qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
    )


def ask(question: str) -> str:
    """
    Ask a question about the uploaded document. Returns the LLM's answer as a string.
    build_index() must be called before this.
    """
    if _qa_chain is None:
        return "⚠️ Please upload a document first."

    # .invoke() runs the full chain: retrieve relevant chunks → send to LLM → return answer
    result = _qa_chain.invoke({"query": question})
    return result["result"]
