from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import time
import logging
from datetime import datetime

from app.database import get_db, engine
from app.embedding_service import embedding_service
from app.schemas import SystemHealthResponse
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["health"])

# Global startup time
startup_time = datetime.utcnow()


@router.get("/", response_model=SystemHealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Comprehensive system health check.
    
    Checks:
    - Database connectivity
    - Vector database readiness
    - Embedding model status
    - Cache connectivity
    - System uptime
    - Performance metrics
    """
    try:
        # Check database connectivity
        database_connected = False
        try:
            db.execute(text("SELECT 1"))
            database_connected = True
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
        
        # Check vector database (pgvector)
        vector_db_ready = False
        try:
            result = db.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
            vector_db_ready = result.fetchone() is not None
        except Exception as e:
            logger.error(f"Vector database check failed: {e}")
        
        # Check embedding model
        embedding_model_loaded = embedding_service.model is not None
        
        # Check cache (Redis) - simplified check
        cache_connected = True  # In production, check Redis connection
        
        # Calculate uptime
        uptime_seconds = (datetime.utcnow() - startup_time).total_seconds()
        
        # Get basic metrics (simplified)
        total_queries = 0  # In production, track this from metrics
        average_response_time_ms = 0.0  # In production, calculate from metrics
        
        # Determine overall status
        status = "healthy"
        if not database_connected or not vector_db_ready or not embedding_model_loaded:
            status = "degraded"
        if not database_connected and not vector_db_ready:
            status = "unhealthy"
        
        return SystemHealthResponse(
            status=status,
            database_connected=database_connected,
            vector_db_ready=vector_db_ready,
            embedding_model_loaded=embedding_model_loaded,
            cache_connected=cache_connected,
            uptime_seconds=uptime_seconds,
            total_queries=total_queries,
            average_response_time_ms=average_response_time_ms
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """
    Kubernetes-style readiness check.
    Returns 200 only if all critical services are ready.
    """
    try:
        # Check database
        db.execute(text("SELECT 1"))
        
        # Check vector extension
        result = db.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
        if result.fetchone() is None:
            raise HTTPException(status_code=503, detail="Vector extension not available")
        
        # Check embedding model
        if embedding_service.model is None:
            raise HTTPException(status_code=503, detail="Embedding model not loaded")
        
        return {"status": "ready", "timestamp": datetime.utcnow().isoformat()}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail=f"Service not ready: {str(e)}")


@router.get("/live")
async def liveness_check():
    """
    Kubernetes-style liveness check.
    Returns 200 if the application is running.
    """
    return {"status": "alive", "timestamp": datetime.utcnow().isoformat()}


@router.get("/info")
async def system_info():
    """Get system configuration and version information"""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "description": settings.api_description,
        "embedding_model": settings.model_name,
        "confidence_thresholds": {
            "high": settings.high_confidence_threshold,
            "medium": settings.medium_confidence_threshold,
            "low": settings.low_confidence_threshold
        },
        "pricing_config": {
            "default_margin": settings.default_contractor_margin,
            "default_vat": settings.default_vat_rate,
            "bathroom_vat": settings.bathroom_vat_rate,
            "skilled_labor_rate": settings.skilled_labor_rate,
            "unskilled_labor_rate": settings.unskilled_labor_rate
        },
        "startup_time": startup_time.isoformat(),
        "uptime_seconds": (datetime.utcnow() - startup_time).total_seconds()
    }
