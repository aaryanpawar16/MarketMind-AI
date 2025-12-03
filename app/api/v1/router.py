from fastapi import APIRouter
from app.api.v1.endpoints import ingestion, query, analytics

api_router = APIRouter()

# Include the Ingestion routes (Scraping/Processing)
api_router.include_router(
    ingestion.router, 
    prefix="/ingest", 
    tags=["Ingestion"]
)

# Include the Query routes (Search/Retrieval)
api_router.include_router(
    query.router, 
    prefix="/search", 
    tags=["Search & Intelligence"]
)

# Include the Analytics routes (Market Pulse)
api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Market Analytics"]
)