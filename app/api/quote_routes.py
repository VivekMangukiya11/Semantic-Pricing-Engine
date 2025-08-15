from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.quote_service import quote_service
from app.schemas import (
    QuoteRequest,
    QuoteResponse,
    QuoteTask as QuoteTaskSchema,
    MaterialItem
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/generate-proposal", tags=["quotes"])


@router.post("/", response_model=QuoteResponse)
async def generate_proposal(
    request: QuoteRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a complete quote from contractor transcript.
    
    Supports natural language queries like:
    - "Need waterproof glue and 60x60cm matte white wall tiles, better quality this time. For bathroom walls in Paris"
    - "colle pour carrelage salle de bain mur blanc"
    - "glue tile interior wet wall high quality PACA"
    """
    try:
        # Generate quote
        quote = quote_service.generate_quote(
            db=db,
            transcript=request.transcript,
            region=request.region,
            user_type=request.user_type.value
        )
        
        # Get cost breakdown
        breakdown = quote_service.get_quote_breakdown(quote)
        
        # Convert tasks to response format
        tasks = []
        for task in quote.tasks:
            # Get materials for this task
            materials = []
            for quote_material in task.materials:
                material_item = MaterialItem(
                    material_name=quote_material.material.material_name if quote_material.material else "Unknown Material",
                    description=quote_material.material.description if quote_material.material else "",
                    unit_price=quote_material.unit_price,
                    unit=quote_material.material.unit if quote_material.material else "",
                    quantity=quote_material.quantity,
                    total_price=quote_material.total_price,
                    similarity_score=quote_material.similarity_score,
                    confidence_tier=quote_material.confidence_tier,
                    source=quote_material.material.source if quote_material.material else None
                )
                materials.append(material_item)
            
            task_schema = QuoteTaskSchema(
                label=task.label,
                materials=materials,
                estimated_duration=task.estimated_duration,
                margin_protected_price=task.margin_protected_price,
                confidence_score=task.confidence_score,
                labor_hours=task.labor_hours,
                labor_cost=task.labor_cost,
                material_cost=task.material_cost,
                vat_amount=task.vat_amount
            )
            tasks.append(task_schema)
        
        return QuoteResponse(
            quote_id=quote.id,
            tasks=tasks,
            total_estimate=quote.total_estimate,
            confidence_score=quote.confidence_score,
            region=quote.region,
            breakdown=breakdown,
            created_at=quote.created_at
        )
        
    except ValueError as e:
        logger.warning(f"Invalid quote request: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating quote: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate quote: {str(e)}")


@router.get("/{quote_id}", response_model=QuoteResponse)
async def get_quote(
    quote_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific quote by ID"""
    try:
        quote = quote_service.get_quote_by_id(db, quote_id)
        if not quote:
            raise HTTPException(status_code=404, detail="Quote not found")
        
        # Get cost breakdown
        breakdown = quote_service.get_quote_breakdown(quote)
        
        # Convert tasks to response format
        tasks = []
        for task in quote.tasks:
            # Get materials for this task
            materials = []
            for quote_material in task.materials:
                material_item = MaterialItem(
                    material_name=quote_material.material.material_name if quote_material.material else "Unknown Material",
                    description=quote_material.material.description if quote_material.material else "",
                    unit_price=quote_material.unit_price,
                    unit=quote_material.material.unit if quote_material.material else "",
                    quantity=quote_material.quantity,
                    total_price=quote_material.total_price,
                    similarity_score=quote_material.similarity_score,
                    confidence_tier=quote_material.confidence_tier,
                    source=quote_material.material.source if quote_material.material else None
                )
                materials.append(material_item)
            
            task_schema = QuoteTaskSchema(
                label=task.label,
                materials=materials,
                estimated_duration=task.estimated_duration,
                margin_protected_price=task.margin_protected_price,
                confidence_score=task.confidence_score,
                labor_hours=task.labor_hours,
                labor_cost=task.labor_cost,
                material_cost=task.material_cost,
                vat_amount=task.vat_amount
            )
            tasks.append(task_schema)
        
        return QuoteResponse(
            quote_id=quote.id,
            tasks=tasks,
            total_estimate=quote.total_estimate,
            confidence_score=quote.confidence_score,
            region=quote.region,
            breakdown=breakdown,
            created_at=quote.created_at
        )
        
    except Exception as e:
        logger.error(f"Error getting quote: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get quote: {str(e)}")


@router.get("/region/{region}")
async def get_quotes_by_region(
    region: str,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get quotes by region"""
    try:
        quotes = quote_service.get_quotes_by_region(db, region, limit)
        return [
            {
                "quote_id": quote.id,
                "transcript": quote.transcript,
                "total_estimate": quote.total_estimate,
                "confidence_score": quote.confidence_score,
                "region": quote.region,
                "created_at": quote.created_at
            }
            for quote in quotes
        ]
    except Exception as e:
        logger.error(f"Error getting quotes by region: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get quotes: {str(e)}")


@router.delete("/{quote_id}")
async def delete_quote(
    quote_id: str,
    db: Session = Depends(get_db)
):
    """Delete a quote"""
    try:
        success = quote_service.delete_quote(db, quote_id)
        if not success:
            raise HTTPException(status_code=404, detail="Quote not found")
        return {"message": "Quote deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting quote: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete quote: {str(e)}")
