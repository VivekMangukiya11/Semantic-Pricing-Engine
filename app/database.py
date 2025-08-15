from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.config import settings

# Create engine with pgvector support
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=10,
    max_overflow=20
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

# Metadata for migrations
metadata = MetaData()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database with pgvector extension and create all tables"""
    from sqlalchemy import text
    
    with engine.connect() as conn:
        # Enable pgvector extension
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    
    # Import models to ensure they are registered
    from app.models import Material, Quote, QuoteTask, QuoteMaterial, Feedback, SystemMetrics
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("Database initialized successfully with pgvector extension")

def generate_uuid():
    """Generate UUID for primary keys"""
    return str(uuid.uuid4())
