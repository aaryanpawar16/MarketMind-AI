from pydantic import BaseModel
from typing import List, Optional, Literal

# --- Ingestion Models ---
class NewsArticleInput(BaseModel):
    id: str
    headline: str
    content: str
    source: str
    published_at: str

class ProcessingResponse(BaseModel):
    status: str
    message: str
    job_id: str

# --- Output/Search Models ---
class StockImpact(BaseModel):
    symbol: str
    confidence: float
    impact_type: Literal['direct', 'sector', 'regulatory']

class NewsArticleOutput(BaseModel):
    id: str
    headline: str
    summary: str
    source: str
    published_at: str
    entities: List[str]
    impact_score: Optional[float] = 0.0
    sentiment: Optional[str] = "Neutral"

class SearchResponse(BaseModel):
    query: str
    expanded_context: str
    results: List[NewsArticleOutput]