from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from app.db.sql_db import Base
from datetime import datetime

class ArticleSQL(Base):
    __tablename__ = "articles"

    id = Column(String, primary_key=True, index=True) # Using string ID (e.g. from Source)
    headline = Column(String, index=True)
    content = Column(Text)
    summary = Column(Text, nullable=True)
    source = Column(String)
    published_at = Column(DateTime)
    
    # AI Enriched Data
    sentiment = Column(String, default="Neutral")
    impact_score = Column(Float, default=0.0)
    
    # Metadata (Entities/Sectors) stored as JSON for flexibility in Hackathon
    # In production, you might normalize this into separate tables
    entities = Column(JSON, default=[]) 
    sectors = Column(JSON, default=[])

    created_at = Column(DateTime, default=datetime.utcnow)

class EntitySQL(Base):
    """
    Lookup table for mapping Stock -> Sector
    Example: HDFCBANK -> Banking
    """
    __tablename__ = "entity_mappings"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True) # e.g., HDFCBANK
    sector = Column(String, index=True)              # e.g., Banking
    description = Column(String, nullable=True)