import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # --- General API Settings ---
    PROJECT_NAME: str = "MarketMind AI"
    API_V1_STR: str = "/api/v1"
    
    # --- LLM / Ollama Settings ---
    # The URL where Ollama is running (default is localhost)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    # The Model to use for logic/extraction (ensure you pull this: `ollama pull llama3.2`)
    LLM_MODEL: str = "llama3.2" 
    
    # The Embedding Model for Vector DB (ensure you pull this: `ollama pull nomic-embed-text` or use HF)
    # Note: We are using HuggingFace in deduplication.py, so this is just for reference or future expansion.
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

    # --- Database Settings ---
    # Path to persist the Chroma Vector DB
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    
    # Path for SQLite (Structured Data)
    SQLITE_URL: str = "sqlite:///./data/marketmind.db"

    class Config:
        # Load variables from a .env file if it exists
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()