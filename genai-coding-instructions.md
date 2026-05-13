# GenAI Starter Projects — AI Coding Assistant Instructions

You are helping a first-time GenAI learner build 5 beginner Python projects.
Build one project at a time. Each project is self-contained in its own folder.
Use simple, readable code with comments explaining every non-obvious line.

---

## Shared Setup (do this once before any project)

```
pip install openai langchain streamlit chromadb sentence-transformers pydantic pypdf2 pandas
```

Set your API key:
```
export OPENAI_API_KEY=sk-...
```

Run any project:
```
streamlit run app.py
```

---

## Project 01 — Simple RAG Application

### What to build
A Streamlit app where the user uploads a PDF or .txt file, then asks questions about it.
The app chunks the document, embeds it into ChromaDB, retrieves relevant chunks, and answers using an LLM.

### Project structure
```
rag-app/
├── app.py          # Streamlit UI — file upload + question input + answer display
├── rag.py          # RAG logic — load, chunk, embed, retrieve, answer
└── requirements.txt
```

### Instructions

**rag.py**
- Use `langchain.document_loaders.PyPDFLoader` for PDFs and `TextLoader` for .txt files
- Split documents with `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)`
- Embed chunks using `OpenAIEmbeddings()` and store in `Chroma` (persist to `./chroma_db`)
- Build a `RetrievalQA` chain with `ChatOpenAI(model="gpt-3.5-turbo")`
- Export two functions: `build_index(file_path)` and `ask(question) -> str`

**app.py**
- `st.file_uploader` that accepts `.pdf` and `.txt`
- Save uploaded file to a temp path, call `build_index(path)`, show a success message
- `st.text_input` for the question, call `ask(question)`, display the answer with `st.write`
- Store the index in `st.session_state` so it persists across questions

---

## Project 02 — LLM Output Validator

### What to build
A Streamlit app where the user submits a prompt and the app ensures the LLM always returns valid JSON matching a schema. If the output is malformed, retry automatically (up to 3 times).

### Project structure
```
llm-validator/
├── app.py          # Streamlit UI — prompt input + structured output display
├── validator.py    # Schema definition + LLM call + retry logic
└── requirements.txt
```

### Instructions

**validator.py**
- Define a Pydantic model `MovieReview` with fields: `title: str`, `rating: int`, `summary: str`, `pros: list[str]`, `cons: list[str]`
- Use `PydanticOutputParser(pydantic_object=MovieReview)`
- Build a `PromptTemplate` that injects `{format_instructions}` from the parser into the prompt
- Wrap the LLM call in a retry loop (max 3 attempts) that catches `OutputParserException`
- Export `get_structured_review(user_prompt: str) -> MovieReview`

**app.py**
- `st.text_area` for user prompt (e.g. "Review the movie Inception")
- On submit, call `get_structured_review`, display each field using `st.metric` and `st.write`
- Show a `st.warning` if a retry was needed, `st.error` if all attempts failed

---

## Project 03 — Chatbot with Memory

### What to build
A Streamlit chat interface with a toggle to switch between two memory modes:
Buffer Memory (remembers everything) and Summary Memory (compresses old messages).

### Project structure
```
chatbot-memory/
├── app.py          # Streamlit chat UI + memory mode toggle
├── chatbot.py      # LangChain conversation chains with both memory types
└── requirements.txt
```

### Instructions

**chatbot.py**
- Build two functions: `get_buffer_chain()` and `get_summary_chain()`
- Both return a `ConversationChain` using `ChatOpenAI(model="gpt-3.5-turbo")`
- Buffer chain uses `ConversationBufferMemory`
- Summary chain uses `ConversationSummaryMemory(llm=ChatOpenAI(...))`
- Export `chat(chain, user_message: str) -> str`

**app.py**
- `st.radio` to pick memory mode: "Buffer" or "Summary"
- When mode changes, reset `st.session_state` and create a new chain
- Render chat history using `st.chat_message` for user and assistant turns
- `st.chat_input` at the bottom; call `chat(chain, message)` and append to history
- Show current memory contents in an `st.expander("View memory")`

---

## Project 04 — Code Interpreter Agent

### What to build
A Streamlit app where the user uploads a CSV, then asks data questions in plain English.
The agent writes Python/Pandas code, runs it against the CSV, and returns the result.

### Project structure
```
code-agent/
├── app.py          # Streamlit UI — CSV upload + question input + result display
├── agent.py        # LangChain agent with PythonREPLTool
└── requirements.txt
```

### Instructions

**agent.py**
- Load the uploaded CSV into a Pandas DataFrame and store it in the local scope
- Use `PythonREPLTool` — inject the DataFrame as a local variable named `df`
- Create a `initialize_agent` with `AgentType.ZERO_SHOT_REACT_DESCRIPTION`
- Include a system message warning the agent to only use `df` and never run unsafe code
- Export `build_agent(csv_path: str)` and `run_query(agent, question: str) -> str`

**app.py**
- `st.file_uploader` for `.csv` files; show a preview with `st.dataframe(df.head())`
- `st.text_input` for the question
- Call `run_query`, display the answer with `st.success`
- Show the agent's reasoning steps in an `st.expander("See agent reasoning")`
- Add a `st.warning` about running AI-generated code in production

---

## Project 05 — Resume Reviewer

### What to build
A Streamlit app where the user uploads a PDF resume and receives structured feedback:
an overall score, a list of strengths, a list of improvements, and a rewrite suggestion.

### Project structure
```
resume-reviewer/
├── app.py          # Streamlit UI — PDF upload + feedback display
├── reviewer.py     # PDF extraction + structured prompt + LLM call
└── requirements.txt
```

### Instructions

**reviewer.py**
- Extract text from the uploaded PDF using `PyPDF2.PdfReader`
- Define a Pydantic model `ResumeFeedback`: `score: int`, `strengths: list[str]`, `improvements: list[str]`, `rewrite_tip: str`
- Use `PydanticOutputParser` + `PromptTemplate` to prompt the LLM with the resume text
- The system prompt should act as a senior recruiter evaluating for clarity, impact, and ATS compatibility
- Export `review_resume(pdf_path: str) -> ResumeFeedback`

**app.py**
- `st.file_uploader` for `.pdf` files
- On upload, call `review_resume`, then display:
  - `st.metric("Score", feedback.score)` out of 10
  - Strengths as green `st.success` bullets
  - Improvements as yellow `st.warning` bullets
  - Rewrite tip in a `st.info` box
- Add a spinner (`st.spinner`) while the LLM is working

---

## General Rules for All Projects

- Use `gpt-3.5-turbo` as the default model (cheapest, fast enough for learning)
- Always load `OPENAI_API_KEY` from environment: `os.environ["OPENAI_API_KEY"]`
- Never hardcode API keys in source files
- Keep each file under 100 lines — split into smaller functions if it grows longer
- Add a one-line comment above every function explaining what it does
- Use `st.session_state` to avoid re-running expensive operations on every Streamlit rerender
