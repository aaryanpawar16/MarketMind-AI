from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from app.models.schemas import SearchResponse, NewsArticleOutput
from app.db.vector_store import get_vector_db

router = APIRouter()

# Initialize Vector DB Connection
vector_db = get_vector_db()

# HARDCODED CONTEXT MAPPING (For the Hackathon "Context Expansion" requirement)
SECTOR_MAP = {
    "hdfc": "Banking",
    "icici": "Banking",
    "sbi": "Banking",
    "kotak": "Banking",
    "infosys": "IT Services",
    "tcs": "IT Services",
    "wipro": "IT Services",
    "reliance": "Energy & Retail",
    "tata motors": "Auto",
    "maruti": "Auto",
    "mahindra": "Auto",
    "rbi": "Economy",
    "fed": "Economy"
}

def _calculate_heuristic_sentiment(text: str) -> str:
    """
    Fallback logic to generate sentiment if AI metadata is missing.
    Useful for Hackathon demos to ensure UI looks good immediately.
    """
    text = text.lower()
    pos_keywords = ["dividend", "buyback", "growth", "profit", "surge", "record", "gain", "bull", "high", "hike"]
    neg_keywords = ["decline", "fall", "loss", "recession", "weak", "crash", "bear", "low", "concern", "inflation"]
    
    score = 0
    for w in pos_keywords:
        if w in text: score += 1
    for w in neg_keywords:
        if w in text: score -= 1
        
    if score > 0: return "Positive"
    if score < 0: return "Negative"
    return "Neutral"

@router.get("/", response_model=SearchResponse)
async def search_news(
    q: str = Query(..., description="Natural language query (e.g., 'HDFC Bank news')"),
    limit: int = 5
):
    """
    Retrieves relevant news based on semantic similarity.
    Performs 'Context Expansion' to include sector-wide news if a specific company is mentioned.
    """
    query_lower = q.lower()
    
    # 1. Context Expansion Logic
    detected_sector = None
    expanded_terms = []
    
    for company, sector in SECTOR_MAP.items():
        if company in query_lower:
            detected_sector = sector
            expanded_terms.append(sector)
            break
    
    final_query = q
    if detected_sector:
        # If user asks for "HDFC", we semantically search for "HDFC OR Banking Sector"
        final_query = f"{q} OR {detected_sector} sector news"
        print(f"🔍 Context Expansion Triggered: '{q}' -> '{final_query}'")

    # 2. REAL SEARCH (ChromaDB)
    results = []
    try:
        # DIAGNOSTIC: Check if DB is populated
        try:
            doc_count = vector_db._collection.count()
            if doc_count == 0:
                print("⚠️ WARNING: Vector DB is empty! You must run the /ingest endpoint.")
                return {
                    "query": q,
                    "expanded_context": "⚠️ Database is empty. Please run POST /ingest first.",
                    "results": []
                }
        except Exception as e:
            print(f"⚠️ Could not check DB count (ignoring): {e}")

        # Fetch results from DB with scores
        docs_and_scores = vector_db.similarity_search_with_score(final_query, k=limit)
        
        for doc, score in docs_and_scores:
            # Read metadata (saved by Extraction Node)
            meta = doc.metadata
            
            # DEBUG LOG: See what data we actually have in the DB
            print(f"📄 Metadata for '{doc.page_content[:20]}...': {meta}")
            
            # Calculate Display Score 
            # Chroma returns distance (lower is better), we convert to 0-1 similarity
            vector_relevance = max(0, 1 - (score / 2)) 
            
            # Use AI Score if available (it comes as a string in metadata, need to cast)
            ai_impact = meta.get("impact_score")
            try:
                final_impact = float(ai_impact) if ai_impact is not None else vector_relevance
            except (ValueError, TypeError):
                final_impact = vector_relevance

            # --- HEURISTIC ENHANCEMENT (Hackathon Fix) ---
            # If AI data is missing/neutral, try to generate it on the fly
            final_sentiment = meta.get("sentiment", "Neutral")
            
            if final_sentiment == "Neutral":
                final_sentiment = _calculate_heuristic_sentiment(doc.page_content)
                # Boost impact for "Major" keywords if it looks like a big event
                if "RBI" in doc.page_content or "Nifty" in doc.page_content or "Sensex" in doc.page_content:
                    final_impact = max(final_impact, 0.75)

            results.append({
                "id": meta.get("id", "unknown"),
                "headline": doc.page_content.split("\n")[0] if doc.page_content else "No Headline",
                "summary": doc.page_content[:200] + "..." if doc.page_content else "",
                "source": meta.get("source", "Unknown Source"),
                "published_at": meta.get("published_at", ""),
                "entities": [], 
                "impact_score": final_impact,
                "sentiment": final_sentiment
            })

    except Exception as e:
        print(f"⚠️ Vector DB Error: {e}")
        return {
            "query": q,
            "expanded_context": "Error connecting to DB",
            "results": []
        }

    return {
        "query": q,
        "expanded_context": f"Sector: {detected_sector}" if detected_sector else "None",
        "results": results
    }