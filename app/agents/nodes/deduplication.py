import os
from typing import Dict, Any
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.agents.state import AgentState
from app.core.config import settings

# --- CONFIGURATION ---
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
PERSIST_DIR = "./data/chroma_db"

# Initialize Embeddings once
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

# Initialize Vector DB
vector_db = Chroma(
    collection_name="financial_news",
    embedding_function=embeddings,
    persist_directory=PERSIST_DIR
)

def deduplication_node(state: AgentState) -> Dict[str, Any]:
    """
    Filters incoming articles against the Vector DB.
    """
    incoming_articles = state["fetched_articles"]
    unique_findings = []
    logs = state.get("logs", [])
    
    logs.append(f"🔎 Deduplication Node: Processing {len(incoming_articles)} articles...")

    for article in incoming_articles:
        # Create a rich representation for semantic search
        query_text = f"{article['headline']} {article['content'][:200]}"
        
        # Search for the most similar existing article
        results = vector_db.similarity_search_with_score(query_text, k=1)
        
        is_duplicate = False
        if results:
            best_match, score = results[0]
            # Chroma returns distance: Lower is more similar.
            # UPDATED: Increased to 0.5 to catch "repo rate" vs "interest rate" phrasing
            if score < 0.5: 
                logs.append(f"❌ Duplicate Detected: '{article['headline']}' (Score: {score:.3f})")
                is_duplicate = True
        
        if not is_duplicate:
            logs.append(f"✅ New Unique Story: {article['headline']}")
            unique_findings.append(article)
            
            # IMMEDIATELY ADD TO DB 
            vector_db.add_texts(
                texts=[query_text],
                metadatas=[{
                    "id": article["id"], 
                    "source": article["source"],
                    "published_at": article["published_at"]
                }]
            )
            
    return {
        "unique_articles": unique_findings,
        "logs": logs
    }