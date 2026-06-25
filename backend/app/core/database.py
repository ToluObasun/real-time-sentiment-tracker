# backend/app/core/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# Since psycopg2-binary is used, we connect using standard synchronous engine
# FastAPI handles running sync database sessions in its threadpool automatically
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Check if connections are alive before using them
    pool_size=10,        # Keep up to 10 connections open
    max_overflow=20      # Allow up to 20 temporary connections beyond the pool size
)

# Create a session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all SQLAlchemy database models
Base = declarative_base()

def get_db():
    """
    Dependency generator that yields a database session and ensures it is closed 
    after the HTTP request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
