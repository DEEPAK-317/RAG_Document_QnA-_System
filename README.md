# 📄 RAG Chat — AI Document Assistant

> **Upload any PDF or DOCX. Ask anything. Get grounded answers — powered by Mistral AI.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)
![Mistral AI](https://img.shields.io/badge/Mistral_AI-Latest-F54E42?style=flat-square&logo=mistral&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5-4CAF50?style=flat-square&logo=databricks&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.1-1C3C3C?style=flat-square&logo=chainlink&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

A production-grade **Retrieval-Augmented Generation (RAG)** application built with FastAPI, ChromaDB, and Mistral AI. Upload documents and ask questions — answers are always grounded in your document content, never hallucinated.

---

## 📸 Screenshots

### Upload & Processing
![Upload Interface](https://github.com/user-attachments/assets/ba17b832-595c-42d5-ac0d-b503d28ce2a5)

### Chat Interface
![Chat Interface](https://github.com/user-attachments/assets/4eb579e1-f203-471c-8159-5f33f077ac38)

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| 📁 **Multi-format Upload** | Supports PDF and DOCX files up to 25MB with drag & drop |
| 💬 **Natural Language Q&A** | Ask questions in plain English — get document-grounded answers |
| 🧠 **Mistral AI** | Powers both embeddings (`mistral-embed`) and generation (`mistral-large-latest`) |
| 🔍 **MMR Retrieval** | Maximal Marginal Relevance for diverse, non-redundant context chunks |
| ⚡ **FastAPI Backend** | Async REST API with clean, modular architecture |
| 🗄️ **ChromaDB** | Persisted vector store for efficient similarity search |
| 🎨 **Premium UI** | Glassmorphism design with dark theme, animations, and responsive layout |
| 📱 **Responsive** | Works seamlessly on both desktop and mobile |

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       PDF RAG CHAT — SYSTEM FLOW                        │
└─────────────────────────────────────────────────────────────────────────┘

  📄 PDF Upload          🔪 Chunking              🧮 Embedding
 ┌──────────┐          ┌──────────────┐         ┌──────────────────┐
 │          │  ──────► │  Recursive   │ ───────► │    Mistral AI    │
 │ Your PDF │          │  CharText    │          │    Embeddings    │
 │  / DOCX  │          │  Splitter    │          │  (mistral-embed) │
 │          │          │  (512 tok)   │          │                  │
 └──────────┘          └──────────────┘          └────────┬─────────┘
                                                           │
                                                           ▼
  💬 User Query          🔍 MMR Retrieval          🗄️ ChromaDB
 ┌──────────┐          ┌──────────────┐         ┌──────────────────┐
 │ "What    │          │   Top-K      │ ◄─────── │   Vector Store   │
 │  is ...?"│ ──────►  │   Chunks     │          │   (Persisted)    │
 │          │          │   (k=5, MMR) │          │                  │
 └──────────┘          └──────┬───────┘          └──────────────────┘
                               │
                               ▼
  ✅ Final Answer        🤖 Mistral LLM            📝 Prompt Template
 ┌──────────┐          ┌──────────────┐         ┌──────────────────┐
 │ Grounded │          │   mistral-   │ ◄─────── │   Context +      │
 │ Response │ ◄──────  │   large-     │          │   User Query     │
 │ + Source │          │   latest     │          │   (Structured)   │
 └──────────┘          └──────────────┘          └──────────────────┘
```

**How it works — 5 steps:**

1. **Ingest** — PDF/DOCX is uploaded and split into 512-token chunks with overlap
2. **Embed** — Each chunk is vectorized using `mistral-embed`
3. **Store** — Vectors are persisted in ChromaDB for reuse across sessions
4. **Retrieve** — User query is embedded; top-k chunks are fetched via MMR
5. **Generate** — Retrieved context + query are sent to `mistral-large-latest` for a grounded answer

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | FastAPI + Python 3.10+ | Async REST API server |
| **LLM** | Mistral AI `mistral-large-latest` | Answer generation |
| **Embeddings** | Mistral AI `mistral-embed` | Semantic vectorization |
| **Vector Store** | ChromaDB 0.5 | Persistent similarity search |
| **Orchestration** | LangChain | RAG pipeline management |
| **PDF Parsing** | PyPDF | PDF text extraction |
| **DOCX Parsing** | python-docx | Word document support |
| **Text Splitting** | `RecursiveCharacterTextSplitter` | Chunking with overlap |
| **Frontend** | HTML + CSS + Vanilla JS | Glassmorphism dark-theme UI |

---

## ⚙️ Setup

### 1. Clone the Repository

```bash
git clone https://github.com/DEEPAK-317/RAG_Document_QnA-_System.git
cd RAG_Document_QnA-_System
```

### 2. Install Dependencies

**Option A — One-click setup (Windows):**

```bash
setup.bat
```

**Option B — Manual setup:**

```bash
python -m venv venv

# Activate virtual environment
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux

pip install -r requirements.txt
```

### 3. Configure Your API Key

Edit the `.env` file and paste your Mistral API key:

```env
MISTRAL_API_KEY=your_actual_mistral_api_key_here
```

> 💡 Get your free API key at [console.mistral.ai](https://console.mistral.ai/)

### 4. Start the Server

```bash
uvicorn app:app --reload
```

Open **http://127.0.0.1:8000** in your browser — you're live! 🎉

---

## 📖 Usage

### 🌐 Web Interface (Recommended)

1. Open `http://127.0.0.1:8000` in your browser
2. Drag & drop or click to upload a **PDF or DOCX** file
3. Wait for the document to be processed and indexed
4. Type your question in the chat input
5. Receive AI-powered, document-grounded answers with source references

### 🖥️ CLI Mode

Prefer the terminal? Use the standalone scripts:

```bash
# Step 1 — Build the vector store from your PDF
python create-db.py

# Step 2 — Start an interactive Q&A session
python main.py
```

---

## 📂 Project Structure

```
RAG-APP/
├── app.py                  # FastAPI application — main server
├── main.py                 # CLI-based interactive Q&A
├── create-db.py            # Standalone vector store builder
├── requirements.txt        # Python dependencies
├── setup.bat               # Windows one-click setup script
├── .env                    # API key config (not committed to git)
├── templates/
│   └── index.html          # Premium glassmorphism chat UI
├── document_loader/        # Temp storage for uploaded documents
└── Chroma-db/              # ChromaDB persisted vector store
```

---

## 🔑 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the chat UI |
| `GET` | `/status` | App state — document loaded, chunk count, etc. |
| `POST` | `/upload` | Upload and process a PDF or DOCX file |
| `POST` | `/ask` | Submit a question; returns grounded answer + sources |
| `POST` | `/reset` | Clear current session and vector store |

---

## 👤 Author

**Deepak Kumar**
- GitHub: [@DEEPAK-317](https://github.com/DEEPAK-317)

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

---

*Built with FastAPI · Mistral AI · ChromaDB · LangChain*
