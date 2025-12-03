MarketMind AI 🧠📈

An AI-Powered Financial News Intelligence System developed for the Tradl Hackathon.

MarketMind AI processes real-time financial news, eliminates duplicates using vector embeddings, and provides context-aware market intelligence using a Multi-Agent architecture.

🚀 Key Features

🧠 Context-Aware Search: Understands that "HDFC" queries should include "Banking Sector" news using semantic expansion.

📉 Intelligent Deduplication: Merges redundant stories (e.g., multiple reports on the same RBI rate hike) using Vector Similarity thresholds.

📊 Market Pulse Dashboard: Real-time analytics showing dominant sentiment, market impact scores, and top news sources.

📰 Live News Ticker: An automated scrolling ticker highlighting high-impact headlines.

🤖 Agentic Workflow: Built with LangGraph for orchestrating ingestion, extraction, and storage.

📸 Application Screenshots

1. Market Pulse & Analytics

Real-time sentiment distribution and automated impact scoring.

2. Intelligence Search (Context Expansion)

Notice how a query for "RBI" automatically pulls in "Economy" sector news.

Try these queries to test the Context-Aware Engine:

"HDFC Bank news" → Returns HDFC stories and broader Banking Sector news.

"RBI policy changes" → Returns specific regulation updates and their economic impact.

"Banking sector update" → Aggregates news across ICICI, SBI, and HDFC.

"Interest rate impact" → Semantically finds articles discussing inflation and repo rates.

🛠️ Tech Stack

Backend: FastAPI, LangChain, LangGraph

AI/ML: Ollama (Mistral/Llama3), Sentence-Transformers (Embeddings)

Database: ChromaDB (Vector), SQLite (Relational)

Frontend: Streamlit (v2.0 Dashboard)

⚙️ Installation

Clone the repository

Install Dependencies:

pip install -r requirements.txt


Setup Ollama:

Install Ollama from ollama.com

Pull required models:

ollama pull mistral
ollama pull nomic-embed-text


🏃‍♂️ How to Run

1. Start the Backend API:

uvicorn app.main:app --reload


2. Start the Dashboard:

streamlit run dashboard.py


3. Ingest Seed Data:

Go to the Dashboard -> Data Ingestion tab.

Toggle "Reset Database" to ON.

Click "Run Ingestion Pipeline".

📂 Project Structure

market-mind-ai/
├── app/
│   ├── agents/         # LangGraph Nodes (Deduplication, Extraction)
│   ├── api/            # FastAPI Endpoints (Ingest, Search)
│   ├── core/           # Config & LLM Factory
│   └── db/             # ChromaDB & SQLite Connections
├── data/               # Local Storage for Vector DB
├── dashboard.py        # Streamlit Frontend (v2.0)
├── requirements.txt
└── README.md
