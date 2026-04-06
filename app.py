import os
import shutil
import logging
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_mistralai import MistralAIEmbeddings, ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate

# ── Setup ────────────────────────────────────────────────────────────
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rag-app")

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
if not MISTRAL_API_KEY or MISTRAL_API_KEY == "your_mistral_api_key_here":
    logger.warning("⚠️  MISTRAL_API_KEY is not set! Please add it to your .env file.")

# ── FastAPI App ──────────────────────────────────────────────────────
app = FastAPI(
    title="RAG Chat App",
    description="Upload PDFs and Word documents and ask questions using Mistral AI",
    version="2.1.0",
)

# ── Path Resolution for Serverless ──────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
TMP_DIR = "/tmp"  # Vercel only allows writing to /tmp

# ── AI Models (Deferred Initialization) ──────────────────────────────
def get_embedding_model():
    return MistralAIEmbeddings(
        model="mistral-embed",
        mistral_api_key=MISTRAL_API_KEY or "dummy_key",
    )

def get_llm():
    return ChatMistralAI(
        model="mistral-large-latest",
        mistral_api_key=MISTRAL_API_KEY or "dummy_key",
        temperature=0.3,
    )


# ── Prompt Template ──────────────────────────────────────────────────
prompt_template = ChatPromptTemplate.from_messages([
    ("system", """You are a highly knowledgeable assistant. Answer questions accurately 
based ONLY on the provided context. If the context does not contain 
enough information to answer the question, clearly state that you 
don't have enough information. 

Format your answers professionally:
- Use clean, nested bullet points (-) for listing items.
- Avoid using excessive structural headings like "###". Use bold text for subheadings instead.
- Ensure clear paragraphs for readability.
- Keep the tone polite, concise, and professional."""),
    ("human", """Context:
{context}

Question: {question}

Please provide a detailed and well-structured answer:""")
])


# ── State ────────────────────────────────────────────────────────────
retriever = None
current_pdf_name = None
current_page_count = 0
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB

# ── Ensure directories exist ─────────────────────────────────────────
os.makedirs("document_loader", exist_ok=True)
os.makedirs("Chroma-db", exist_ok=True)


# ── Routes ───────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main chat UI."""
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/status")
async def status():
    """Return current app state — which PDF is loaded, etc."""
    return {
        "pdf_loaded": retriever is not None,
        "pdf_name": current_pdf_name,
        "page_count": current_page_count,
    }


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process a PDF or Word file for RAG."""
    global retriever, current_pdf_name, current_page_count

    # Validate file type
    ext = file.filename.lower().split('.')[-1]
    if ext not in ["pdf", "docx"]:
        raise HTTPException(status_code=400, detail="Only PDF and Word (.docx) files are allowed.")

    # Read and validate size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({len(contents) // (1024*1024)}MB). Maximum is 25MB."
        )

    # Save file temporarily to Serverless /tmp directory
    file_path = os.path.join(TMP_DIR, file.filename)
    try:
        with open(file_path, "wb") as f:
            f.write(contents)

        logger.info(f"📄 Processing {ext.upper()}: {file.filename} ({len(contents) // 1024}KB)")

        # Load Document based on extension
        if ext == "pdf":
            loader = PyPDFLoader(file_path)
            docs = loader.load()
        elif ext == "docx":
            loader = Docx2txtLoader(file_path)
            docs = loader.load()
        
        page_count = len(docs)

        if page_count == 0:
            raise HTTPException(status_code=400, detail="Document appears to be empty or unreadable.")

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_documents(docs)

        logger.info(f"📦 Created {len(chunks)} chunks from {page_count} pages")

        # Clear old vector store if exists
        if os.path.exists("Chroma-db"):
            try:
                shutil.rmtree("Chroma-db")
            except Exception as e:
                logger.warning(f"Could not delete Chroma-db folder: {e}")

        # Build new vector store in-memory (no file locking issues on Windows)
        # Using Ephemeral client implicitly for Serverless environments
        vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=get_embedding_model(),
        )

        # Create MMR retriever for diverse, relevant context
        retriever = vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={"k": 4, "fetch_k": 10, "lambda_mult": 0.5},
        )

        current_pdf_name = file.filename
        current_page_count = page_count

        logger.info(f"✅ RAG system ready for: {file.filename}")

        return {
            "message": f"{ext.upper()} uploaded successfully! {page_count} units processed into {len(chunks)} chunks.",
            "filename": file.filename,
            "pages": page_count,
            "chunks": len(chunks),
        }


    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error processing PDF: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    finally:
        # Cleanup temp file
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/ask")
async def ask_question(data: dict):
    """Ask a question about the uploaded PDF."""
    global retriever

    if retriever is None:
        raise HTTPException(status_code=400, detail="Please upload a PDF first before asking questions.")

    query = data.get("question", "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        # Retrieve relevant documents using MMR
        docs = retriever.invoke(query)
        context = "\n\n".join([doc.page_content for doc in docs])

        # Generate answer
        final_prompt = prompt_template.invoke({
            "context": context,
            "question": query,
        })

        response = get_llm().invoke(final_prompt)

        logger.info(f"💬 Q: {query[:80]}... → answered")

        return {
            "answer": response.content,
            "sources": len(docs),
        }

    except Exception as e:
        logger.error(f"❌ Error answering question: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")


@app.post("/reset")
async def reset():
    """Clear the current PDF and vector store."""
    global retriever, current_pdf_name, current_page_count

    retriever = None
    current_pdf_name = None
    current_page_count = 0

    if os.path.exists("Chroma-db"):
        try:
            shutil.rmtree("Chroma-db")
        except Exception:
            pass

    return {"message": "Session reset successfully. You can upload a new PDF."}