from sqlalchemy import Column, String, Float, DateTime, Text, Integer, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base, generate_uuid
import uuid


class Material(Base):
    __tablename__ = "materials"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    material_name = Column(String(500), nullable=False, index=True)
    description = Column(Text, nullable=False)
    unit_price = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)
    region = Column(String(100), nullable=False, index=True)
    vendor = Column(String(200))
    vat_rate = Column(Float, default=0.20)
    quality_score = Column(Integer, default=3)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    source = Column(String(500))
    embedding = Column("embedding", Text)  # Will be converted to vector in migration
    
    # Relationships
    quote_materials = relationship("QuoteMaterial", back_populates="material")
    
    def __repr__(self):
        return f"<Material(id={self.id}, name='{self.material_name}', price={self.unit_price})>"


class Quote(Base):
    __tablename__ = "quotes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transcript = Column(Text, nullable=False)
    total_estimate = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    region = Column(String(100))
    user_type = Column(String(50), default="contractor")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    tasks = relationship("QuoteTask", back_populates="quote", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="quote", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Quote(id={self.id}, total={self.total_estimate}, confidence={self.confidence_score})>"


class QuoteTask(Base):
    __tablename__ = "quote_tasks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quote_id = Column(UUID(as_uuid=True), ForeignKey("quotes.id"), nullable=False)
    label = Column(String(200), nullable=False)
    estimated_duration = Column(String(50))
    margin_protected_price = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    labor_hours = Column(Float, default=0.0)
    labor_cost = Column(Float, default=0.0)
    material_cost = Column(Float, default=0.0)
    vat_amount = Column(Float, default=0.0)
    
    # Relationships
    quote = relationship("Quote", back_populates="tasks")
    materials = relationship("QuoteMaterial", back_populates="task", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<QuoteTask(id={self.id}, label='{self.label}', price={self.margin_protected_price})>"


class QuoteMaterial(Base):
    __tablename__ = "quote_materials"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("quote_tasks.id"), nullable=False)
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    similarity_score = Column(Float, nullable=False)
    confidence_tier = Column(String(20), nullable=False)
    
    # Relationships
    task = relationship("QuoteTask", back_populates="materials")
    material = relationship("Material", back_populates="quote_materials")
    
    def __repr__(self):
        return f"<QuoteMaterial(id={self.id}, quantity={self.quantity}, price={self.total_price})>"


class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quote_id = Column(UUID(as_uuid=True), ForeignKey("quotes.id"), nullable=False)
    user_type = Column(String(50), nullable=False)
    verdict = Column(String(50), nullable=False)  # overpriced, underpriced, accurate
    comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Feedback analysis fields
    material_confidence_impact = Column(Float, default=0.0)
    pricing_confidence_impact = Column(Float, default=0.0)
    regional_confidence_impact = Column(Float, default=0.0)
    
    # Relationships
    quote = relationship("Quote", back_populates="feedback")
    
    def __repr__(self):
        return f"<Feedback(id={self.id}, verdict='{self.verdict}', user_type='{self.user_type}')>"


class SystemMetrics(Base):
    __tablename__ = "system_metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    metric_name = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, nullable=False)
    metric_data = Column(JSONB)  # Additional structured data
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<SystemMetrics(id={self.id}, name='{self.metric_name}', value={self.metric_value})>"
