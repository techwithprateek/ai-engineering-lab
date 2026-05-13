"""
RAG App — Streamlit UI
-----------------------
This file is the front-end. It lets the user:
1. Upload a PDF or TXT file
2. Ask questions about it
3. See the AI's answer
"""

import os
import tempfile
import streamlit as st
from rag import build_index, ask

# --- Page config (must be the first Streamlit call) ---
st.set_page_config(page_title="📄 RAG App", page_icon="📄")

st.title("📄 Ask Your Document")
st.write("Upload a PDF or TXT file, then ask questions about it!")

# --- File uploader ---
uploaded_file = st.file_uploader(
    "Choose a file",
    type=["pdf", "txt"],
    help="Upload a PDF or plain text file",
)

if uploaded_file is not None:
    # Only build the index when a NEW file is uploaded.
    # st.session_state persists values across Streamlit reruns.
    # Without this, the index would be rebuilt every time the user types a question!
    if "indexed_file" not in st.session_state or st.session_state.indexed_file != uploaded_file.name:

        with st.spinner("📚 Reading and indexing your document... (this takes a moment)"):
            # Save the uploaded file to a temporary location on disk.
            # LangChain loaders need a real file path, not an in-memory buffer.
            suffix = ".pdf" if uploaded_file.name.endswith(".pdf") else ".txt"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name  # e.g. /tmp/tmpXYZ.pdf

            # Build the vector index from the saved file
            build_index(tmp_path)

            # Clean up the temp file now that the index is built
            os.unlink(tmp_path)

        # Remember which file we indexed so we don't redo it on the next rerun
        st.session_state.indexed_file = uploaded_file.name
        st.success(f"✅ '{uploaded_file.name}' indexed successfully!")

    # --- Question input ---
    question = st.text_input(
        "💬 Ask a question about your document",
        placeholder="e.g. What is the main topic of this document?",
    )

    if question:
        with st.spinner("🤔 Thinking..."):
            answer = ask(question)

        st.write("### 📝 Answer")
        st.write(answer)
