from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


class ConfidenceTier(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class VerdictType(str, Enum):
    OVERPRICED = "overpriced"
    UNDERPRICED = "underpriced"
    ACCURATE = "accurate"


class UserType(str, Enum):
    CONTRACTOR = "contractor"
    CLIENT = "client"


# Material Search Schemas
class MaterialSearchRequest(BaseModel):
    query: str = Field(..., description="Semantic search query")
    region: Optional[str] = Field(None, description="Target region")
    unit: Optional[str] = Field(None, description="Filter by unit type")
    quality_score: Optional[int] = Field(None, ge=1, le=5, description="Minimum quality score")
    vendor: Optional[str] = Field(None, description="Filter by vendor")
    limit: Optional[int] = Field(10, ge=1, le=50, description="Maximum number of results")


class MaterialSearchResult(BaseModel):
    material_name: str
    description: str
    unit_price: float
    unit: str
    region: str
    vendor: Optional[str]
    vat_rate: float
    quality_score: int
    similarity_score: float
    confidence_tier: ConfidenceTier
    updated_at: datetime
    source: Optional[str]


class MaterialSearchResponse(BaseModel):
    results: List[MaterialSearchResult]
    total_count: int
    query_time_ms: float
    confidence_distribution: Dict[str, int]


# Quote Generation Schemas
class QuoteRequest(BaseModel):
    transcript: str = Field(..., description="Contractor voice transcript")
    region: Optional[str] = Field(None, description="Target region")
    user_type: UserType = Field(UserType.CONTRACTOR, description="User type")


class MaterialItem(BaseModel):
    material_name: str
    description: str
    unit_price: float
    unit: str
    quantity: float
    total_price: float
    similarity_score: float
    confidence_tier: ConfidenceTier
    source: Optional[str]


class QuoteTask(BaseModel):
    label: str
    materials: List[MaterialItem]
    estimated_duration: str
    margin_protected_price: float
    confidence_score: float
    labor_hours: float
    labor_cost: float
    material_cost: float
    vat_amount: float


class QuoteResponse(BaseModel):
    quote_id: UUID
    tasks: List[QuoteTask]
    total_estimate: float
    confidence_score: float
    region: Optional[str]
    breakdown: Dict[str, float] = Field(..., description="Cost breakdown by category")
    created_at: datetime


# Feedback Schemas
class FeedbackRequest(BaseModel):
    quote_id: UUID
    user_type: UserType
    verdict: VerdictType
    comment: Optional[str] = Field(None, description="Optional feedback comment")
    
    @validator('comment')
    def validate_comment(cls, v):
        if v is not None and len(v.strip()) == 0:
            return None
        return v


class FeedbackResponse(BaseModel):
    feedback_id: UUID
    quote_id: UUID
    user_type: UserType
    verdict: VerdictType
    comment: Optional[str]
    created_at: datetime
    impact_analysis: Dict[str, float] = Field(..., description="Impact on system confidence")


# System Health Schemas
class SystemHealthResponse(BaseModel):
    status: str
    database_connected: bool
    vector_db_ready: bool
    embedding_model_loaded: bool
    cache_connected: bool
    uptime_seconds: float
    total_queries: int
    average_response_time_ms: float


# Error Schemas
class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Material Management Schemas
class MaterialCreate(BaseModel):
    material_name: str = Field(..., min_length=1, max_length=500)
    description: str = Field(..., min_length=1)
    unit_price: float = Field(..., gt=0)
    unit: str = Field(..., min_length=1, max_length=50)
    region: str = Field(..., min_length=1, max_length=100)
    vendor: Optional[str] = Field(None, max_length=200)
    vat_rate: float = Field(0.20, ge=0, le=1)
    quality_score: int = Field(3, ge=1, le=5)
    source: Optional[str] = Field(None, max_length=500)


class MaterialUpdate(BaseModel):
    material_name: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, min_length=1)
    unit_price: Optional[float] = Field(None, gt=0)
    unit: Optional[str] = Field(None, min_length=1, max_length=50)
    region: Optional[str] = Field(None, min_length=1, max_length=100)
    vendor: Optional[str] = Field(None, max_length=200)
    vat_rate: Optional[float] = Field(None, ge=0, le=1)
    quality_score: Optional[int] = Field(None, ge=1, le=5)
    source: Optional[str] = Field(None, max_length=500)


class MaterialResponse(BaseModel):
    id: UUID
    material_name: str
    description: str
    unit_price: float
    unit: str
    region: str
    vendor: Optional[str]
    vat_rate: float
    quality_score: int
    updated_at: datetime
    source: Optional[str]
    
    class Config:
        from_attributes = True
