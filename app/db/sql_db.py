from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# 1. Create Engine
# connect_args={"check_same_thread": False} is needed only for SQLite
engine = create_engine(
    settings.SQLITE_URL, 
    connect_args={"check_same_thread": False}
)

# 2. Create Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Create Base class for models
Base = declarative_base()

def get_db():
    """
    Dependency function for FastAPI to get a DB session.
    Usage: def my_endpoint(db: Session = Depends(get_db)):
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Creates tables if they don't exist.
    Call this in app/main.py on startup.
    """
    # Import models here so Base knows about them before creating tables
    from app.models.domain import ArticleSQL, EntitySQL
    Base.metadata.create_all(bind=engine)