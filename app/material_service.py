from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, text
from typing import List, Optional, Dict, Any, Tuple
import numpy as np
import time
import logging
from app.models import Material
from app.embedding_service import embedding_service
from app.schemas import MaterialSearchResult, ConfidenceTier
from app.config import settings

logger = logging.getLogger(__name__)


class MaterialService:
    def __init__(self):
        self.embedding_service = embedding_service
    
    def search_materials_semantic(
        self, 
        db: Session, 
        query: str, 
        region: Optional[str] = None,
        unit: Optional[str] = None,
        quality_score: Optional[int] = None,
        vendor: Optional[str] = None,
        limit: int = 10
    ) -> Tuple[List[MaterialSearchResult], float, Dict[str, int]]:
        """Search materials using semantic similarity"""
        start_time = time.time()
        
        try:
            # Preprocess query
            processed_query = self.embedding_service.preprocess_query(query)
            
            # Encode query
            query_embedding = self.embedding_service.encode_text(processed_query)
            
            # Build base query
            db_query = db.query(Material)
            
            # Apply filters
            if region:
                db_query = db_query.filter(Material.region.ilike(f"%{region}%"))
            
            if unit:
                db_query = db_query.filter(Material.unit.ilike(f"%{unit}%"))
            
            if quality_score:
                db_query = db_query.filter(Material.quality_score >= quality_score)
            
            if vendor:
                db_query = db_query.filter(Material.vendor.ilike(f"%{vendor}%"))
            
            # Get all matching materials
            materials = db_query.limit(1000).all()  # Limit for performance
            
            if not materials:
                return [], 0.0, {}
            
            # Prepare material texts and convert stored embeddings back to vectors
            material_texts = []
            material_embeddings = []
            
            for material in materials:
                text = f"{material.material_name} {material.description}"
                material_texts.append(text)
                
                # Convert stored embedding string back to vector
                if material.embedding:
                    try:
                        embedding_vector = np.array([float(x) for x in material.embedding.split(',')])
                        material_embeddings.append(embedding_vector)
                    except (ValueError, AttributeError):
                        # If embedding is invalid, generate new one
                        embedding_vector = self.embedding_service.encode_text(text)
                        material_embeddings.append(embedding_vector)
                else:
                    # Generate embedding if not stored
                    embedding_vector = self.embedding_service.encode_text(text)
                    material_embeddings.append(embedding_vector)
            
            # Convert to numpy array
            material_embeddings = np.array(material_embeddings)
            
            # Compute similarities
            similarities = self.embedding_service.compute_similarity(query_embedding, material_embeddings)
            
            # Create results with similarity scores
            results = []
            for i, material in enumerate(materials):
                similarity_score = float(similarities[i])
                
                if similarity_score >= settings.similarity_threshold:
                    confidence_tier = self.embedding_service.get_confidence_tier(similarity_score)
                    
                    result = MaterialSearchResult(
                        material_name=material.material_name,
                        description=material.description,
                        unit_price=material.unit_price,
                        unit=material.unit,
                        region=material.region,
                        vendor=material.vendor,
                        vat_rate=material.vat_rate,
                        quality_score=material.quality_score,
                        similarity_score=similarity_score,
                        confidence_tier=ConfidenceTier(confidence_tier),
                        updated_at=material.updated_at,
                        source=material.source
                    )
                    results.append(result)
            
            # Sort by similarity score (descending)
            results.sort(key=lambda x: x.similarity_score, reverse=True)
            
            # Apply limit
            results = results[:limit]
            
            # Calculate confidence distribution
            confidence_distribution = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
            for result in results:
                confidence_distribution[result.confidence_tier.value] += 1
            
            query_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            return results, query_time, confidence_distribution
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            raise
    
    def get_material_by_id(self, db: Session, material_id: str) -> Optional[Material]:
        """Get material by ID"""
        try:
            return db.query(Material).filter(Material.id == material_id).first()
        except Exception as e:
            logger.error(f"Error getting material by ID: {e}")
            raise
    
    def get_materials(self, db: Session, limit: int = 100, offset: int = 0) -> List[Material]:
        """Get all materials with pagination"""
        try:
            return db.query(Material).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting materials: {e}")
            raise
    
    def get_materials_by_region(self, db: Session, region: str, limit: int = 100) -> List[Material]:
        """Get materials by region"""
        try:
            return db.query(Material).filter(Material.region.ilike(f"%{region}%")).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting materials by region: {e}")
            raise
    
    def get_materials_by_vendor(self, db: Session, vendor: str, limit: int = 100) -> List[Material]:
        """Get materials by vendor"""
        try:
            return db.query(Material).filter(Material.vendor.ilike(f"%{vendor}%")).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting materials by vendor: {e}")
            raise
    
    def create_material(self, db: Session, material_data: Dict[str, Any]) -> Material:
        """Create a new material"""
        try:
            # Generate embedding for the material
            material_text = f"{material_data['material_name']} {material_data['description']}"
            embedding = self.embedding_service.encode_text(material_text)
            
            # Convert embedding to string for storage
            embedding_str = ','.join(map(str, embedding))
            
            material = Material(
                material_name=material_data['material_name'],
                description=material_data['description'],
                unit_price=material_data['unit_price'],
                unit=material_data['unit'],
                region=material_data['region'],
                vendor=material_data.get('vendor'),
                vat_rate=material_data.get('vat_rate', 0.20),
                quality_score=material_data.get('quality_score', 3),
                source=material_data.get('source'),
                embedding=embedding_str
            )
            
            db.add(material)
            db.commit()
            db.refresh(material)
            
            return material
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating material: {e}")
            raise
    
    def update_material(self, db: Session, material_id: str, update_data: Dict[str, Any]) -> Optional[Material]:
        """Update an existing material"""
        try:
            material = self.get_material_by_id(db, material_id)
            if not material:
                return None
            
            # Update fields
            for field, value in update_data.items():
                if hasattr(material, field) and value is not None:
                    setattr(material, field, value)
            
            # Update embedding if name or description changed
            if 'material_name' in update_data or 'description' in update_data:
                material_text = f"{material.material_name} {material.description}"
                embedding = self.embedding_service.encode_text(material_text)
                embedding_str = ','.join(map(str, embedding))
                material.embedding = embedding_str
            
            db.commit()
            db.refresh(material)
            
            return material
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating material: {e}")
            raise
    
    def delete_material(self, db: Session, material_id: str) -> bool:
        """Delete a material"""
        try:
            material = self.get_material_by_id(db, material_id)
            if not material:
                return False
            
            db.delete(material)
            db.commit()
            
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting material: {e}")
            raise
    
    def get_material_statistics(self, db: Session) -> Dict[str, Any]:
        """Get material database statistics"""
        try:
            total_materials = db.query(func.count(Material.id)).scalar()
            
            regions = db.query(Material.region, func.count(Material.id)).group_by(Material.region).all()
            vendors = db.query(Material.vendor, func.count(Material.id)).group_by(Material.vendor).filter(Material.vendor.isnot(None)).all()
            
            avg_price = db.query(func.avg(Material.unit_price)).scalar()
            min_price = db.query(func.min(Material.unit_price)).scalar()
            max_price = db.query(func.max(Material.unit_price)).scalar()
            
            return {
                "total_materials": total_materials,
                "regions": dict(regions),
                "vendors": dict(vendors),
                "price_stats": {
                    "average": float(avg_price) if avg_price else 0.0,
                    "minimum": float(min_price) if min_price else 0.0,
                    "maximum": float(max_price) if max_price else 0.0
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting material statistics: {e}")
            raise


# Global material service instance
material_service = MaterialService()
