"""
create-db.py — Standalone script to pre-build the ChromaDB vector store
from a PDF in the document_loader/ directory.

Usage:
    python create-db.py
"""
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_mistralai import MistralAIEmbeddings

load_dotenv()

# Load PDF
pdf_path = os.path.join(os.path.dirname(__file__), "document_loader", "deeplearning.pdf")
if not os.path.exists(pdf_path):
    print(f"❌ PDF not found at: {pdf_path}")
    exit(1)

print(f"📄 Loading PDF: {pdf_path}")
loader = PyPDFLoader(pdf_path)
docs = loader.load()
print(f"   → {len(docs)} pages loaded")

# Split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""],
)
chunks = splitter.split_documents(docs)
print(f"📦 Created {len(chunks)} chunks")

# Build vector store with Mistral embeddings
embedding_model = MistralAIEmbeddings(
    model="mistral-embed",
    mistral_api_key=os.getenv("MISTRAL_API_KEY"),
)

print("🔨 Building ChromaDB vector store...")
vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embedding_model,
    persist_directory="Chroma-db",
)

print(f"✅ Vector store created successfully at ./Chroma-db/")
print(f"   → {len(chunks)} document chunks indexed")