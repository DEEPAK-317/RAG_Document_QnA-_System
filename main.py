"""
main.py — CLI-based RAG system for asking questions from a pre-built ChromaDB.
Run this AFTER create-db.py to query documents from the terminal.

Usage:
    python main.py
"""
import os
from dotenv import load_dotenv
from langchain_mistralai import MistralAIEmbeddings, ChatMistralAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# ── Setup Models ─────────────────────────────────────────────────────
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
if not MISTRAL_API_KEY or MISTRAL_API_KEY == "your_mistral_api_key_here":
    print("❌ Please set your MISTRAL_API_KEY in the .env file!")
    exit(1)

embedding_model = MistralAIEmbeddings(
    model="mistral-embed",
    mistral_api_key=MISTRAL_API_KEY,
)

# ── Load Vector Store ────────────────────────────────────────────────
if not os.path.exists("Chroma-db"):
    print("❌ ChromaDB not found. Run 'python create-db.py' first!")
    exit(1)

vector_store = Chroma(
    embedding_function=embedding_model,
    persist_directory="Chroma-db",
)

retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 4, "fetch_k": 10, "lambda_mult": 0.5},
)

# ── LLM ──────────────────────────────────────────────────────────────
llm = ChatMistralAI(
    model="mistral-large-latest",
    mistral_api_key=MISTRAL_API_KEY,
    temperature=0.3,
)

# ── Prompt Template ──────────────────────────────────────────────────
prompt_template = ChatPromptTemplate.from_messages([
    ("system", """You are a highly knowledgeable assistant. Answer questions accurately 
based ONLY on the provided context. If the context does not contain 
enough information, clearly state that you don't have enough information."""),
    ("human", """Context:
{context}

Question: {question}

Please provide a detailed answer:""")
])

# ── Interactive Loop ─────────────────────────────────────────────────
print("=" * 50)
print("  🧠 RAG System Ready — Powered by Mistral AI")
print("=" * 50)
print("  Type your question and press Enter.")
print("  Type 'quit' or '0' to exit.\n")

while True:
    query = input("📝 You: ").strip()
    if query.lower() in ("0", "quit", "exit", "q"):
        print("\n👋 Goodbye!")
        break

    if not query:
        continue

    docs = retriever.invoke(query)
    context = "\n\n".join([doc.page_content for doc in docs])

    final_prompt = prompt_template.invoke({
        "context": context,
        "question": query,
    })
    response = llm.invoke(final_prompt)

    print(f"\n🤖 AI: {response.content}\n")
    print("-" * 50)
