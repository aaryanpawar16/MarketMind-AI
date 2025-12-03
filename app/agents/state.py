from typing import TypedDict, List, Dict, Any, Optional
from app.models.schemas import NewsArticleInput

class AgentState(TypedDict):
    # INPUT: Raw articles coming from the API
    fetched_articles: List[Dict[str, Any]] 
    
    # PROCESSING: Articles that survived the deduplication process
    unique_articles: List[Dict[str, Any]]
    
    # OUTPUT: Final structured data ready for database insertion
    # Keys will be article IDs, values will be extraction results
    extracted_intelligence: Dict[str, Any]
    
    # LOGGING: Trace of what happened (for debugging)
    logs: List[str]