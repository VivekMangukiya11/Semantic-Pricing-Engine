from sqlalchemy.orm import Session
from typing import List, Dict, Any, Tuple, Optional
import logging
import re
from datetime import datetime
from app.models import Quote, QuoteTask, QuoteMaterial, Material
from app.material_service import material_service
from app.embedding_service import embedding_service
from app.schemas import QuoteTask as QuoteTaskSchema, MaterialItem, ConfidenceTier
from app.config import settings

logger = logging.getLogger(__name__)


class QuoteService:
    def __init__(self):
        self.material_service = material_service
        self.embedding_service = embedding_service
    
    def generate_quote(self, db: Session, transcript: str, region: Optional[str] = None, user_type: str = "contractor") -> Quote:
        """Generate a complete quote from contractor transcript"""
        try:
            # Extract material requirements from transcript
            requirements = self.embedding_service.extract_material_requirements(transcript)
            
            if not requirements:
                raise ValueError("No material requirements found in transcript")
            
            # Create quote
            quote = Quote(
                transcript=transcript,
                region=region,
                user_type=user_type,
                total_estimate=0.0,
                confidence_score=0.0
            )
            
            db.add(quote)
            db.commit()
            db.refresh(quote)
            
            # Generate tasks for each requirement
            tasks = []
            total_material_cost = 0.0
            total_labor_cost = 0.0
            total_vat = 0.0
            confidence_scores = []
            
            for req in requirements:
                task = self._create_task_for_requirement(db, quote.id, req, region)
                if task:
                    tasks.append(task)
                    total_material_cost += task.material_cost
                    total_labor_cost += task.labor_cost
                    total_vat += task.vat_amount
                    confidence_scores.append(task.confidence_score)
            
            # Calculate total estimate with margin
            total_cost = total_material_cost + total_labor_cost + total_vat
            margin_amount = total_cost * settings.default_contractor_margin
            total_estimate = total_cost + margin_amount
            
            # Calculate overall confidence score
            overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
            
            # Update quote
            quote.total_estimate = total_estimate
            quote.confidence_score = overall_confidence
            
            db.commit()
            db.refresh(quote)
            
            return quote
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error generating quote: {e}")
            raise
    
    def _create_task_for_requirement(self, db: Session, quote_id: str, requirement: Dict[str, Any], region: Optional[str]) -> Optional[QuoteTask]:
        """Create a task for a specific material requirement"""
        try:
            # Build search query based on requirement
            search_query = self._build_search_query(requirement)
            
            # Search for materials
            results, _, _ = self.material_service.search_materials_semantic(
                db=db,
                query=search_query,
                region=region,
                limit=5
            )
            
            if not results:
                logger.warning(f"No materials found for requirement: {requirement}")
                return None
            
            # Select best material
            best_material_result = results[0]
            
            # Try to get the actual material from database
            best_material = None
            if hasattr(best_material_result, 'id'):
                best_material = self.material_service.get_material_by_id(db, str(best_material_result.id))
            
            # If material not found in database, create a placeholder
            if not best_material:
                # Create a placeholder material from search result
                best_material = Material(
                    material_name=best_material_result.material_name,
                    description=best_material_result.description,
                    unit_price=best_material_result.unit_price,
                    unit=best_material_result.unit,
                    region=best_material_result.region,
                    vendor=best_material_result.vendor,
                    vat_rate=best_material_result.vat_rate,
                    quality_score=best_material_result.quality_score,
                    source=best_material_result.source
                )
                # Add to database
                db.add(best_material)
                db.commit()
                db.refresh(best_material)
            
            # Calculate quantities and costs
            quantity = self._estimate_quantity(requirement)
            material_cost = best_material_result.unit_price * quantity
            
            # Calculate labor
            labor_hours = self._estimate_labor_hours(requirement, quantity)
            labor_cost = labor_hours * settings.skilled_labor_rate
            
            # Calculate VAT
            vat_rate = self._determine_vat_rate(requirement, best_material_result.vat_rate)
            vat_amount = (material_cost + labor_cost) * vat_rate
            
            # Calculate total task cost
            task_cost = material_cost + labor_cost + vat_amount
            
            # Apply margin
            margin_amount = task_cost * settings.default_contractor_margin
            margin_protected_price = task_cost + margin_amount
            
            # Create task
            task = QuoteTask(
                quote_id=quote_id,
                label=self._generate_task_label(requirement),
                estimated_duration=self._format_duration(labor_hours),
                margin_protected_price=margin_protected_price,
                confidence_score=best_material_result.similarity_score,
                labor_hours=labor_hours,
                labor_cost=labor_cost,
                material_cost=material_cost,
                vat_amount=vat_amount
            )
            
            db.add(task)
            db.commit()
            db.refresh(task)
            
            # Create quote material entry
            quote_material = QuoteMaterial(
                task_id=task.id,
                material_id=best_material.id,
                quantity=quantity,
                unit_price=best_material_result.unit_price,
                total_price=material_cost,
                similarity_score=best_material_result.similarity_score,
                confidence_tier=best_material_result.confidence_tier.value
            )
            
            db.add(quote_material)
            db.commit()
            
            return task
            
        except Exception as e:
            logger.error(f"Error creating task for requirement: {e}")
            return None
    
    def _build_search_query(self, requirement: Dict[str, Any]) -> str:
        """Build semantic search query from requirement"""
        query_parts = []
        
        if requirement.get('type') == 'tile':
            query_parts.append('tile')
            if requirement.get('size'):
                query_parts.append(requirement['size'])
            if requirement.get('finish'):
                query_parts.append(requirement['finish'])
            if requirement.get('color'):
                query_parts.append(requirement['color'])
            if requirement.get('surface'):
                query_parts.append(f"{requirement['surface']} tile")
        
        elif requirement.get('type') == 'adhesive':
            query_parts.append('adhesive')
            if requirement.get('waterproof'):
                query_parts.append('waterproof')
            if requirement.get('application'):
                query_parts.append(f"{requirement['application']} adhesive")
        
        elif requirement.get('type') == 'cement':
            query_parts.append('cement')
            if requirement.get('application'):
                query_parts.append(requirement['application'])
        
        return ' '.join(query_parts)
    
    def _estimate_quantity(self, requirement: Dict[str, Any]) -> float:
        """Estimate material quantity based on requirement"""
        # Default quantities (in m² for tiles, kg for adhesives, etc.)
        if requirement.get('type') == 'tile':
            # Assume 20m² for a typical bathroom
            return 20.0
        elif requirement.get('type') == 'adhesive':
            # Assume 4kg per m² for tile adhesive
            return 80.0  # 20m² * 4kg/m²
        elif requirement.get('type') == 'cement':
            # Assume 50kg for outdoor work
            return 50.0
        
        return 1.0
    
    def _estimate_labor_hours(self, requirement: Dict[str, Any], quantity: float) -> float:
        """Estimate labor hours based on requirement and quantity"""
        if requirement.get('type') == 'tile':
            # Tile installation: 2.5 hours per m²
            return quantity * settings.tile_installation_rate
        elif requirement.get('type') == 'adhesive':
            # Adhesive application: 0.5 hours per m²
            return quantity / 4 * settings.glue_application_rate  # Convert kg to m²
        elif requirement.get('type') == 'cement':
            # Cement work: 1 hour per 10kg
            return quantity / 10
        
        return 1.0
    
    def _determine_vat_rate(self, requirement: Dict[str, Any], material_vat: float) -> float:
        """Determine VAT rate based on requirement and material"""
        # Bathroom renovations get 10% VAT
        if any(word in str(requirement).lower() for word in ['bathroom', 'salle de bain', 'shower', 'douche']):
            return settings.bathroom_vat_rate
        
        # Use material VAT rate as fallback
        return material_vat
    
    def _generate_task_label(self, requirement: Dict[str, Any]) -> str:
        """Generate human-readable task label"""
        if requirement.get('type') == 'tile':
            surface = requirement.get('surface', 'surface')
            size = requirement.get('size', '')
            finish = requirement.get('finish', '')
            color = requirement.get('color', '')
            
            parts = [f"Install {size} {finish} {color} tiles on {surface}"]
            return ' '.join(filter(None, parts))
        
        elif requirement.get('type') == 'adhesive':
            application = requirement.get('application', 'general')
            waterproof = "waterproof " if requirement.get('waterproof') else ""
            return f"Apply {waterproof}adhesive for {application}"
        
        elif requirement.get('type') == 'cement':
            application = requirement.get('application', 'general')
            return f"Apply cement for {application} work"
        
        return f"Install {requirement.get('type', 'material')}"
    
    def _format_duration(self, hours: float) -> str:
        """Format labor hours into human-readable duration"""
        if hours < 1:
            return f"{int(hours * 60)} minutes"
        elif hours < 8:
            return f"{hours:.1f} hours"
        else:
            days = hours / 8
            return f"{days:.1f} days"
    
    def get_quote_breakdown(self, quote: Quote) -> Dict[str, float]:
        """Get cost breakdown for a quote"""
        total_material = sum(task.material_cost for task in quote.tasks)
        total_labor = sum(task.labor_cost for task in quote.tasks)
        total_vat = sum(task.vat_amount for task in quote.tasks)
        total_margin = quote.total_estimate - (total_material + total_labor + total_vat)
        
        return {
            "materials": total_material,
            "labor": total_labor,
            "vat": total_vat,
            "margin": total_margin,
            "total": quote.total_estimate
        }
    
    def get_quote_by_id(self, db: Session, quote_id: str) -> Optional[Quote]:
        """Get quote by ID with all related data"""
        return db.query(Quote).filter(Quote.id == quote_id).first()
    
    def get_quotes_by_region(self, db: Session, region: str, limit: int = 100) -> List[Quote]:
        """Get quotes by region"""
        return db.query(Quote).filter(Quote.region.ilike(f"%{region}%")).limit(limit).all()
    
    def delete_quote(self, db: Session, quote_id: str) -> bool:
        """Delete a quote and all related data"""
        try:
            quote = self.get_quote_by_id(db, quote_id)
            if not quote:
                return False
            
            db.delete(quote)
            db.commit()
            
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting quote: {e}")
            raise


# Global quote service instance
quote_service = QuoteService()
