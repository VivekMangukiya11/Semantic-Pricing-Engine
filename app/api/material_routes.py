from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import time
import logging

from app.database import get_db
from app.material_service import material_service
from app.schemas import (
    MaterialSearchRequest, 
    MaterialSearchResponse, 
    MaterialSearchResult,
    MaterialCreate,
    MaterialUpdate,
    MaterialResponse
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/materials", tags=["materials"])


@router.get("/search", response_model=MaterialSearchResponse)
async def search_materials(
    query: str = Query(..., description="Semantic search query"),
    region: Optional[str] = Query(None, description="Target region"),
    unit: Optional[str] = Query(None, description="Filter by unit type"),
    quality_score: Optional[int] = Query(None, ge=1, le=5, description="Minimum quality score"),
    vendor: Optional[str] = Query(None, description="Filter by vendor"),
    limit: Optional[int] = Query(10, ge=1, le=50, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    Search materials using semantic similarity.
    
    Supports fuzzy, vague, and multilingual queries like:
    - "cement white waterproof glue"
    - "colle carrelage salle de bain PACA"
    - "matte tiles for bathroom wall"
    """
    try:
        start_time = time.time()
        
        # Perform semantic search
        results, query_time, confidence_distribution = material_service.search_materials_semantic(
            db=db,
            query=query,
            region=region,
            unit=unit,
            quality_score=quality_score,
            vendor=vendor,
            limit=limit
        )
        
        # Log search metrics
        total_time = (time.time() - start_time) * 1000
        logger.info(f"Material search completed in {total_time:.2f}ms - Query: '{query}', Results: {len(results)}")
        
        return MaterialSearchResponse(
            results=results,
            total_count=len(results),
            query_time_ms=query_time,
            confidence_distribution=confidence_distribution
        )
        
    except Exception as e:
        logger.error(f"Error in material search: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/", response_model=list[MaterialResponse])
async def list_materials(
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """List all materials with pagination"""
    try:
        materials = material_service.get_materials(db, limit=limit, offset=offset)
        return [MaterialResponse.from_orm(material) for material in materials]
    except Exception as e:
        logger.error(f"Error listing materials: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list materials: {str(e)}")


@router.post("/", response_model=MaterialResponse)
async def create_material(
    material_data: MaterialCreate,
    db: Session = Depends(get_db)
):
    """Create a new material with automatic embedding generation"""
    try:
        material = material_service.create_material(db, material_data.dict())
        return MaterialResponse.from_orm(material)
    except Exception as e:
        logger.error(f"Error creating material: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create material: {str(e)}")


@router.get("/{material_id}", response_model=MaterialResponse)
async def get_material(
    material_id: str,
    db: Session = Depends(get_db)
):
    """Get material by ID"""
    material = material_service.get_material_by_id(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return MaterialResponse.from_orm(material)


@router.put("/{material_id}", response_model=MaterialResponse)
async def update_material(
    material_id: str,
    material_data: MaterialUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing material"""
    try:
        material = material_service.update_material(db, material_id, material_data.dict(exclude_unset=True))
        if not material:
            raise HTTPException(status_code=404, detail="Material not found")
        return MaterialResponse.from_orm(material)
    except Exception as e:
        logger.error(f"Error updating material: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update material: {str(e)}")


@router.delete("/{material_id}")
async def delete_material(
    material_id: str,
    db: Session = Depends(get_db)
):
    """Delete a material"""
    try:
        success = material_service.delete_material(db, material_id)
        if not success:
            raise HTTPException(status_code=404, detail="Material not found")
        return {"message": "Material deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting material: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete material: {str(e)}")


@router.get("/region/{region}")
async def get_materials_by_region(
    region: str,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get materials by region"""
    materials = material_service.get_materials_by_region(db, region, limit)
    return [MaterialResponse.from_orm(material) for material in materials]


@router.get("/vendor/{vendor}")
async def get_materials_by_vendor(
    vendor: str,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get materials by vendor"""
    materials = material_service.get_materials_by_vendor(db, vendor, limit)
    return [MaterialResponse.from_orm(material) for material in materials]


@router.get("/stats/overview")
async def get_material_statistics(db: Session = Depends(get_db)):
    """Get material database statistics"""
    try:
        stats = material_service.get_material_statistics(db)
        return stats
    except Exception as e:
        logger.error(f"Error getting material statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")
