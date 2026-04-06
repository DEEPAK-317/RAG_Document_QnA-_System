# 📄 RAG Chat — AI Document Assistant

A professional RAG (Retrieval-Augmented Generation) application that lets you upload PDF and Word documents and ask questions about them using natural language, powered by **Mistral AI**.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square)
![Mistral](https://img.shields.io/badge/Mistral_AI-Latest-F54E42?style=flat-square)
![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5-green?style=flat-square)

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| 📁 **Document Upload** | Upload any PDF or DOCX file (up to 25MB) with drag & drop |
| 💬 **Natural Language Q&A** | Ask questions about your document in plain English |
| 🧠 **Mistral AI** | Powered by Mistral AI for embeddings + LLM |
| 🔍 **MMR Retrieval** | Smart retrieval for diverse, relevant context |
| ⚡ **FastAPI Backend** | Clean, fast REST API with professional chat UI |
| 🗄️ **ChromaDB** | Vector store for efficient document search |
| 🎨 **Premium UI** | Glassmorphism design with animations & dark theme |
| 📱 **Responsive** | Works great on desktop and mobile |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI, Python, LangChain |
| LLM | Mistral AI (mistral-large-latest) |
| Embeddings | Mistral AI Embeddings (mistral-embed) |
| Vector Store | ChromaDB |
| PDF Processing | PyPDF |
| Frontend | HTML, CSS, JavaScript |
| Text Splitting | LangChain RecursiveCharacterTextSplitter |

---

## ⚙️ Setup

### 1. Clone the repository
```bash
git clone https://github.com/DEEPAK-317/RAG_Document_QnA-_System.git
cd RAG_Document_QnA-_System
```

### 2. Install dependencies

**Option A — Using setup script (Windows):**
```bash
setup.bat
```

**Option B — Manual:**
```bash
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
```

### 3. Set your API key
Edit the `.env` file and add your Mistral API key:
```
MISTRAL_API_KEY=your_actual_mistral_api_key_here
```

> 💡 Get your free Mistral API key at [console.mistral.ai](https://console.mistral.ai/)

### 4. Run the app
```bash
uvicorn app:app --reload
```

Then open **http://127.0.0.1:8000** in your browser.

---

## 📖 Usage

### Web Interface (Recommended)
1. Open the app in your browser
2. Drag & drop or click to upload a PDF
3. Wait for processing to complete
4. Ask questions in the chat input
5. Get AI-powered answers based on your document

### CLI Mode
If you prefer the terminal:
```bash
# First, create the vector store from a PDF
python create-db.py

# Then, run the interactive Q&A
python main.py
```

---

## 📂 Project Structure
```
RAG-APP/
├── app.py              # FastAPI web application
├── main.py             # CLI-based Q&A interface
├── create-db.py        # Standalone DB builder script
├── requirements.txt    # Python dependencies
├── setup.bat           # Windows one-click setup
├── .env                # API key configuration
├── templates/
│   └── index.html      # Professional chat UI
├── document_loader/    # Temp storage for uploaded PDFs
└── Chroma-db/          # ChromaDB vector store
```

---

## 🔑 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the chat UI |
| `GET` | `/status` | Get current app state |
| `POST` | `/upload` | Upload and process a PDF |
| `POST` | `/ask` | Ask a question about the PDF |
| `POST` | `/reset` | Clear session and vector store |

---

## 👤 Author

**Deepak Kumar**
- GitHub: [@DEEPAK-317](https://github.com/DEEPAK-317)

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
