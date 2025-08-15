import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database - Use localhost for local development, postgres for Docker
    database_url: str = "postgresql://pricing_user:pricing_password@localhost:5432/pricing_engine"
    
    # Redis - Use localhost for local development, redis for Docker
    redis_url: str = "redis://localhost:6379"
    
    # Embedding Model
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # API Settings
    api_title: str = "Smart Semantic Pricing Engine"
    api_version: str = "1.0.0"
    api_description: str = "Donizo's core pricing brain for renovation job pricing"
    
    # Confidence Thresholds
    high_confidence_threshold: float = 0.85
    medium_confidence_threshold: float = 0.70
    low_confidence_threshold: float = 0.50
    
    # Pricing Logic
    default_contractor_margin: float = 0.25  # 25%
    default_vat_rate: float = 0.20  # 20%
    bathroom_vat_rate: float = 0.10  # 10% for bathroom renovations
    
    # Labor Estimates (hours per m²)
    tile_installation_rate: float = 2.5  # hours per m²
    glue_application_rate: float = 0.5   # hours per m²
    preparation_rate: float = 1.0        # hours per m²
    
    # Labor Costs (€/hour)
    skilled_labor_rate: float = 35.0
    unskilled_labor_rate: float = 25.0
    
    # Vector Search
    max_search_results: int = 10
    similarity_threshold: float = 0.3
    
    # Caching
    cache_ttl: int = 3600  # 1 hour
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"


settings = Settings()
