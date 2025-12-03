from fastapi import APIRouter
from app.db.vector_store import get_vector_db
from pydantic import BaseModel
from typing import Dict, List

router = APIRouter()

class MarketPulseResponse(BaseModel):
    total_articles: int
    sentiment_distribution: Dict[str, int]
    avg_impact_score: float
    top_sources: Dict[str, int]

@router.get("/pulse", response_model=MarketPulseResponse)
async def get_market_pulse():
    """
    Aggregates data from the Vector DB to provide a high-level market overview.
    Useful for Dashboard Charts (Pie Charts, Trend Lines).
    """
    vector_db = get_vector_db()
    
    # 1. Fetch all documents (Limit to 100 for hackathon performance)
    # Chroma doesn't have a "get_all" optimized for aggregation, so we fetch by ID if possible
    # or just use get() to retrieve metadata
    try:
        data = vector_db.get() # Fetches metadata for all docs
        metadatas = data['metadatas']
        
        if not metadatas:
            return {
                "total_articles": 0,
                "sentiment_distribution": {"Positive": 0, "Neutral": 0, "Negative": 0},
                "avg_impact_score": 0.0,
                "top_sources": {}
            }

        # 2. Calculate Stats
        total = len(metadatas)
        sentiments = {"Positive": 0, "Neutral": 0, "Negative": 0}
        total_impact = 0.0
        sources = {}

        for meta in metadatas:
            # Sentiment Count
            sent = meta.get("sentiment", "Neutral")
            sentiments[sent] = sentiments.get(sent, 0) + 1
            
            # Impact Score Average
            try:
                impact = float(meta.get("impact_score", 0))
            except:
                impact = 0
            total_impact += impact
            
            # Source Count
            src = meta.get("source", "Unknown")
            sources[src] = sources.get(src, 0) + 1

        avg_impact = total_impact / total if total > 0 else 0

        return {
            "total_articles": total,
            "sentiment_distribution": sentiments,
            "avg_impact_score": round(avg_impact, 2),
            "top_sources": dict(sorted(sources.items(), key=lambda item: item[1], reverse=True)[:5])
        }

    except Exception as e:
        print(f"Analytics Error: {e}")
        return {
            "total_articles": 0,
            "sentiment_distribution": {},
            "avg_impact_score": 0.0,
            "top_sources": {}
        }