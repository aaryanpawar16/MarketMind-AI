from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.router import api_router
from app.db.sql_db import init_db

# 1. Lifespan Event Handler
# This ensures that when the server starts, the database tables are created automatically.
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 MarketMind AI is starting up...")
    print(f"💾 Initializing Database at {settings.SQLITE_URL}...")
    init_db()  # Creates tables if they don't exist
    yield
    print("🛑 MarketMind AI is shutting down...")

# 2. Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
    description="AI-Powered Financial News Intelligence System"
)

# 3. CORS Middleware
# Allows your frontend (running on a different port) to communicate with this backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Include API Router
# All routes defined in app/api/v1/endpoints are now active
app.include_router(api_router, prefix=settings.API_V1_STR)

# 5. Root/Health Check Endpoint
@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "status": "Operational 🟢",
        "docs_url": "/docs",
        "version": "1.0.0"
    }