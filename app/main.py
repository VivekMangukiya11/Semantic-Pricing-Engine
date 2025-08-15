from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import logging
from contextlib import asynccontextmanager

from app.config import settings
from app.database import init_db
from app.embedding_service import embedding_service
from app.api import material_routes, quote_routes, feedback_routes, health_routes

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Smart Semantic Pricing Engine...")
    
    try:
        # Initialize database
        init_db()
        logger.info("Database initialized successfully")
        
        # Load embedding model
        if embedding_service.model is None:
            logger.error("Failed to load embedding model")
            raise RuntimeError("Embedding model not available")
        logger.info("Embedding model loaded successfully")
        
        logger.info("Application startup completed successfully")
        
    except Exception as e:
        logger.error(f"Application startup failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Smart Semantic Pricing Engine...")


# Create FastAPI application
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred",
            "timestamp": time.time()
        }
    )


# Include API routes
app.include_router(material_routes.router, prefix="/api/v1")
app.include_router(quote_routes.router, prefix="/api/v1")
app.include_router(feedback_routes.router, prefix="/api/v1")
app.include_router(health_routes.router, prefix="/api/v1")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Smart Semantic Pricing Engine v1.0.0",
        "description": "Donizo's core pricing brain for renovation job pricing",
        "status": "operational",
        "docs": "/docs",
        "health": "/api/v1/health",
        "endpoints": {
            "material_search": "/api/v1/material/price",
            "quote_generation": "/api/v1/generate-proposal",
            "feedback": "/api/v1/feedback"
        }
    }


# API version endpoint
@app.get("/api/version")
async def get_version():
    """Get API version information"""
    return {
        "version": settings.api_version,
        "name": settings.api_title,
        "description": settings.api_description
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower()
    )
