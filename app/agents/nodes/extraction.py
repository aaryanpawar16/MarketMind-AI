import json
from typing import Dict, Any
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.agents.state import AgentState
from app.core.config import settings
from app.db.vector_store import get_vector_db # Import DB Connection

# --- LLM SETUP ---
llm = ChatOllama(
    base_url=settings.OLLAMA_BASE_URL,
    model=settings.LLM_MODEL,
    format="json",
    temperature=0
)

# --- PROMPT ---
extraction_prompt = ChatPromptTemplate.from_messages([
    ("system", """
    You are a Financial Intelligence AI. 
    Extract the following fields from the news text:
    1. entities (List of companies mentioned)
    2. sectors (List of industry sectors involved)
    3. impact_score (Float 0.0 to 1.0, how significant is this news for the stock market?)
    4. sentiment (Positive, Negative, or Neutral)
    5. summary (One sentence summary)

    Return ONLY valid JSON.
    """),
    ("user", "Analyze this news:\nHeadline: {headline}\nContent: {content}")
])

def extraction_node(state: AgentState) -> Dict[str, Any]:
    unique_articles = state["unique_articles"]
    logs = state.get("logs", [])
    
    # Initialize DB to update metadata
    vector_db = get_vector_db()

    logs.append(f"🧠 Extraction Node: Analyzing {len(unique_articles)} unique stories...")
    
    chain = extraction_prompt | llm | JsonOutputParser()

    for article in unique_articles:
        try:
            # 1. Run LLM
            response = chain.invoke({
                "headline": article["headline"],
                "content": article["content"]
            })
            
            # 2. Update Vector DB Metadata with AI Insights
            # We must convert lists to strings because ChromaDB metadata is flat
            new_metadata = {
                "id": article["id"],
                "source": article["source"],
                "published_at": article["published_at"],
                "sentiment": response.get("sentiment", "Neutral"),
                "impact_score": response.get("impact_score", 0.5),
                "entities": str(response.get("entities", [])),
                "sectors": str(response.get("sectors", []))
            }
            
            # Update the specific document by ID
            vector_db._collection.update(
                ids=[article["id"]],
                metadatas=[new_metadata]
            )
            
            logs.append(f"✅ AI Analysis Saved: {article['headline'][:30]}... ({response.get('sentiment')})")
            
        except Exception as e:
            logs.append(f"⚠️ Error extracting {article['id']}: {str(e)}")

    return {
        "logs": logs
    }