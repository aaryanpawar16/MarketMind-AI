from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from app.models.schemas import NewsArticleInput, ProcessingResponse
from app.agents.workflow import build_market_mind_graph
from app.db.vector_store import get_vector_db
from typing import List
import json
import os

router = APIRouter()

# Initialize the graph once (or lazy load it)
graph = build_market_mind_graph()

def run_agent_workflow(articles: List[NewsArticleInput]):
    """
    Background task to process articles through LangGraph.
    """
    # Convert Pydantic models to dicts for the State
    article_dicts = [article.model_dump() for article in articles]
    
    # Initial State
    initial_state = {
        "fetched_articles": article_dicts,
        "unique_articles": [],
        "final_report": "",
        "logs": [] # Initialize logs container
    }
    
    # Trigger the LangGraph pipeline
    try:
        print(f"🚀 Starting background processing for {len(articles)} articles...")
        
        # Capture the final state to access the logs
        final_state = graph.invoke(initial_state)
        
        # --- PRINT AGENT LOGS TO TERMINAL ---
        print("\n--- 🧠 AGENT THOUGHT PROCESS ---")
        for log in final_state.get("logs", []):
            print(log)
        print("--------------------------------\n")
        
        print("✅ Background processing complete.")
    except Exception as e:
        print(f"❌ Error in background processing: {e}")

@router.post("/", response_model=ProcessingResponse)
async def ingest_news(
    payload: List[NewsArticleInput], 
    background_tasks: BackgroundTasks
):
    if not payload:
        raise HTTPException(status_code=400, detail="No articles provided")
    background_tasks.add_task(run_agent_workflow, payload)
    return {
        "status": "accepted",
        "message": f"Received {len(payload)} articles. Processing started in background.",
        "job_id": "auto-generated-id"
    }

# --- FALLBACK DATA ---
FALLBACK_SEED_DATA = [
  {
    "id": "RBI-001",
    "headline": "RBI increases repo rate by 25 basis points to combat inflation",
    "content": "The Reserve Bank of India (RBI) Monetary Policy Committee has decided to raise the repo rate by 25 basis points to 6.75%. The governor cited persistent core inflation as the primary driver for this hawkish move. Markets had largely priced in this hike.",
    "source": "Financial Express",
    "published_at": "2024-05-20T09:00:00Z"
  },
  {
    "id": "RBI-002",
    "headline": "Reserve Bank hikes interest rates by 0.25% in surprise move",
    "content": "In a move to tame rising prices, the central bank of India has hiked the lending rate by 0.25 percentage points. This takes the repo rate to 6.75%. Analysts believe this might be the last hike in the current cycle.",
    "source": "Mint",
    "published_at": "2024-05-20T09:15:00Z"
  },
  {
    "id": "HDFC-001",
    "headline": "HDFC Bank announces 15% dividend, board approves stock buyback",
    "content": "Private lender HDFC Bank has declared a final dividend of Rs 19 per share. Additionally, the board has approved a proposal for a stock buyback worth Rs 10,000 crore via the open market route.",
    "source": "Business Standard",
    "published_at": "2024-05-20T10:00:00Z"
  },
  {
    "id": "BANK-001",
    "headline": "Banking sector NPAs decline to 5-year low, credit growth at 16%",
    "content": "The gross non-performing assets (GNPA) of the Indian banking sector have fallen to a multi-year low of 3.9%. Credit growth remains robust at 16% YoY, driven by retail and services sector demand.",
    "source": "Economic Times",
    "published_at": "2024-05-20T10:30:00Z"
  },
  {
    "id": "IT-SEC-001",
    "headline": "Nifty IT index falls 2% amid fears of recession in the West",
    "content": "Tech stocks dragged the market down today as the Nifty IT index shed 2%. Weak guidance from major players and recessionary fears in the US are weighing on sentiment.",
    "source": "MoneyControl",
    "published_at": "2024-05-20T12:30:00Z"
  }
]

@router.post("/seed", response_model=ProcessingResponse)
async def seed_news_data(
    background_tasks: BackgroundTasks,
    reset_db: bool = Query(False, description="Set to True to wipe the DB before seeding. Use this to fix duplicates.")
):
    """
    hackathon helper: Loads data/news_seed.json and ingests it automatically.
    """
    # 1. Handle DB Reset if requested
    if reset_db:
        print("🧹 Clearing Database (Reset requested)...")
        try:
             db = get_vector_db()
             # Fetch all IDs to delete them
             existing_data = db.get()
             if existing_data and existing_data['ids']:
                 db.delete(ids=existing_data['ids'])
                 print(f"🗑️ Deleted {len(existing_data['ids'])} existing records.")
             else:
                 print("ℹ️ Database was already empty.")
        except Exception as e:
            print(f"⚠️ Error clearing DB: {e}")

    # 2. Load Data
    file_path = "data/news_seed.json"
    data = []
    
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                print(f"📂 Loaded {len(data)} articles from {file_path}")
        except Exception as e:
            print(f"⚠️ Error reading seed file: {e}")
    
    if not data:
        print("⚠️ Seed file missing/empty. Using embedded fallback data.")
        data = FALLBACK_SEED_DATA

    try:
        articles = [NewsArticleInput(**item) for item in data]
        background_tasks.add_task(run_agent_workflow, articles)
        return {
            "status": "accepted",
            "message": f"Seeding {len(articles)} articles (Reset DB: {reset_db}).",
            "job_id": "seed-job"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process seed data: {str(e)}")