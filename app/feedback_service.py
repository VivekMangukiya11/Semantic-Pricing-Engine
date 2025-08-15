from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime, timedelta
from app.models import Feedback, Quote, QuoteTask, Material, SystemMetrics
from app.schemas import VerdictType, UserType

logger = logging.getLogger(__name__)


class FeedbackService:
    def __init__(self):
        pass
    
    def create_feedback(
        self, 
        db: Session, 
        quote_id: str, 
        user_type: UserType, 
        verdict: VerdictType, 
        comment: Optional[str] = None
    ) -> Feedback:
        """Create feedback and analyze its impact on system confidence"""
        try:
            # Get the quote
            quote = db.query(Quote).filter(Quote.id == quote_id).first()
            if not quote:
                raise ValueError(f"Quote {quote_id} not found")
            
            # Analyze feedback impact
            impact_analysis = self._analyze_feedback_impact(db, quote, verdict, user_type)
            
            # Create feedback record
            feedback = Feedback(
                quote_id=quote_id,
                user_type=user_type.value,
                verdict=verdict.value,
                comment=comment,
                material_confidence_impact=impact_analysis.get('material_confidence_impact', 0.0),
                pricing_confidence_impact=impact_analysis.get('pricing_confidence_impact', 0.0),
                regional_confidence_impact=impact_analysis.get('regional_confidence_impact', 0.0)
            )
            
            db.add(feedback)
            db.commit()
            db.refresh(feedback)
            
            # Update system metrics
            self._update_system_metrics(db, feedback, impact_analysis)
            
            return feedback
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating feedback: {e}")
            raise
    
    def _analyze_feedback_impact(
        self, 
        db: Session, 
        quote: Quote, 
        verdict: VerdictType, 
        user_type: UserType
    ) -> Dict[str, float]:
        """Analyze how feedback impacts system confidence"""
        impact_analysis = {
            'material_confidence_impact': 0.0,
            'pricing_confidence_impact': 0.0,
            'regional_confidence_impact': 0.0
        }
        
        try:
            # Base impact values
            base_impact = 0.1  # 10% impact
            
            # Adjust based on user type
            if user_type == UserType.CONTRACTOR:
                base_impact *= 1.5  # Contractors have higher weight
            elif user_type == UserType.CLIENT:
                base_impact *= 0.8  # Clients have lower weight
            
            # Adjust based on verdict
            if verdict == VerdictType.OVERPRICED:
                impact_analysis['pricing_confidence_impact'] = -base_impact
                impact_analysis['material_confidence_impact'] = -base_impact * 0.5
            elif verdict == VerdictType.UNDERPRICED:
                impact_analysis['pricing_confidence_impact'] = base_impact
                impact_analysis['material_confidence_impact'] = base_impact * 0.5
            elif verdict == VerdictType.ACCURATE:
                impact_analysis['pricing_confidence_impact'] = base_impact * 0.3
                impact_analysis['material_confidence_impact'] = base_impact * 0.3
            
            # Regional impact analysis
            if quote.region:
                regional_impact = self._analyze_regional_patterns(db, quote.region, verdict)
                impact_analysis['regional_confidence_impact'] = regional_impact
            
            # Material-specific impact
            material_impact = self._analyze_material_patterns(db, quote, verdict)
            impact_analysis['material_confidence_impact'] += material_impact
            
            return impact_analysis
            
        except Exception as e:
            logger.error(f"Error analyzing feedback impact: {e}")
            return impact_analysis
    
    def _analyze_regional_patterns(self, db: Session, region: str, verdict: VerdictType) -> float:
        """Analyze pricing patterns in specific regions"""
        try:
            # Get recent feedback for this region
            recent_feedback = db.query(Feedback).join(Quote).filter(
                and_(
                    Quote.region.ilike(f"%{region}%"),
                    Feedback.created_at >= datetime.utcnow() - timedelta(days=90)
                )
            ).all()
            
            if not recent_feedback:
                return 0.0
            
            # Calculate regional bias
            overpriced_count = sum(1 for f in recent_feedback if f.verdict == VerdictType.OVERPRICED.value)
            underpriced_count = sum(1 for f in recent_feedback if f.verdict == VerdictType.UNDERPRICED.value)
            accurate_count = sum(1 for f in recent_feedback if f.verdict == VerdictType.ACCURATE.value)
            
            total_feedback = len(recent_feedback)
            
            # Calculate regional confidence impact
            if verdict == VerdictType.OVERPRICED:
                # If region tends to be overpriced, this feedback reinforces the pattern
                if overpriced_count > underpriced_count:
                    return -0.05  # Reinforce overpricing pattern
                else:
                    return 0.05   # Contradict pattern
            elif verdict == VerdictType.UNDERPRICED:
                # If region tends to be underpriced, this feedback reinforces the pattern
                if underpriced_count > overpriced_count:
                    return -0.05  # Reinforce underpricing pattern
                else:
                    return 0.05   # Contradict pattern
            elif verdict == VerdictType.ACCURATE:
                # Accurate feedback improves regional confidence
                return 0.02
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Error analyzing regional patterns: {e}")
            return 0.0
    
    def _analyze_material_patterns(self, db: Session, quote: Quote, verdict: VerdictType) -> float:
        """Analyze material-specific pricing patterns"""
        try:
            material_impact = 0.0
            
            # Analyze each task's materials
            for task in quote.tasks:
                for material in task.materials:
                    # Get material feedback history
                    material_feedback = db.query(Feedback).join(Quote).join(QuoteTask).join(QuoteMaterial).filter(
                        QuoteMaterial.material_id == material.material_id
                    ).all()
                    
                    if material_feedback:
                        # Calculate material-specific confidence impact
                        material_verdicts = [f.verdict for f in material_feedback]
                        overpriced_ratio = material_verdicts.count(VerdictType.OVERPRICED.value) / len(material_verdicts)
                        underpriced_ratio = material_verdicts.count(VerdictType.UNDERPRICED.value) / len(material_verdicts)
                        
                        if verdict == VerdictType.OVERPRICED:
                            if overpriced_ratio > 0.6:  # Material tends to be overpriced
                                material_impact -= 0.03
                            else:
                                material_impact += 0.03
                        elif verdict == VerdictType.UNDERPRICED:
                            if underpriced_ratio > 0.6:  # Material tends to be underpriced
                                material_impact -= 0.03
                            else:
                                material_impact += 0.03
            
            return material_impact
            
        except Exception as e:
            logger.error(f"Error analyzing material patterns: {e}")
            return 0.0
    
    def _update_system_metrics(self, db: Session, feedback: Feedback, impact_analysis: Dict[str, float]):
        """Update system-wide metrics based on feedback"""
        try:
            # Track feedback volume
            self._track_metric(db, "feedback_volume", 1.0, {
                "user_type": feedback.user_type,
                "verdict": feedback.verdict,
                "quote_id": str(feedback.quote_id)
            })
            
            # Track confidence impacts
            for impact_type, impact_value in impact_analysis.items():
                if impact_value != 0.0:
                    self._track_metric(db, f"confidence_impact_{impact_type}", impact_value, {
                        "user_type": feedback.user_type,
                        "verdict": feedback.verdict
                    })
            
            # Track accuracy trends
            if feedback.verdict == VerdictType.ACCURATE.value:
                self._track_metric(db, "accuracy_rate", 1.0, {"user_type": feedback.user_type})
            else:
                self._track_metric(db, "accuracy_rate", 0.0, {"user_type": feedback.user_type})
            
        except Exception as e:
            logger.error(f"Error updating system metrics: {e}")
    
    def _track_metric(self, db: Session, metric_name: str, value: float, metadata: Dict[str, Any]):
        """Track a system metric"""
        try:
            metric = SystemMetrics(
                metric_name=metric_name,
                metric_value=value,
                metric_data=metadata
            )
            db.add(metric)
            db.commit()
        except Exception as e:
            logger.error(f"Error tracking metric {metric_name}: {e}")
    
    def get_feedback_analytics(self, db: Session, days: int = 30) -> Dict[str, Any]:
        """Get feedback analytics for the specified period"""
        try:
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Get feedback in period
            feedback = db.query(Feedback).filter(
                Feedback.created_at >= start_date
            ).all()
            
            if not feedback:
                return {
                    "total_feedback": 0,
                    "accuracy_rate": 0.0,
                    "verdict_distribution": {},
                    "user_type_distribution": {},
                    "confidence_trends": {}
                }
            
            # Calculate statistics
            total_feedback = len(feedback)
            accurate_feedback = sum(1 for f in feedback if f.verdict == VerdictType.ACCURATE.value)
            accuracy_rate = accurate_feedback / total_feedback if total_feedback > 0 else 0.0
            
            # Verdict distribution
            verdict_distribution = {}
            for f in feedback:
                verdict_distribution[f.verdict] = verdict_distribution.get(f.verdict, 0) + 1
            
            # User type distribution
            user_type_distribution = {}
            for f in feedback:
                user_type_distribution[f.user_type] = user_type_distribution.get(f.user_type, 0) + 1
            
            # Confidence trends
            confidence_trends = {
                "material_confidence_impact": sum(f.material_confidence_impact for f in feedback),
                "pricing_confidence_impact": sum(f.pricing_confidence_impact for f in feedback),
                "regional_confidence_impact": sum(f.regional_confidence_impact for f in feedback)
            }
            
            return {
                "total_feedback": total_feedback,
                "accuracy_rate": accuracy_rate,
                "verdict_distribution": verdict_distribution,
                "user_type_distribution": user_type_distribution,
                "confidence_trends": confidence_trends
            }
            
        except Exception as e:
            logger.error(f"Error getting feedback analytics: {e}")
            raise
    
    def get_feedback_by_quote_id(self, db: Session, quote_id: str) -> List[Feedback]:
        """Get all feedback for a specific quote"""
        return db.query(Feedback).filter(Feedback.quote_id == quote_id).all()
    
    def get_feedback_by_user_type(self, db: Session, user_type: UserType, limit: int = 100) -> List[Feedback]:
        """Get feedback by user type"""
        return db.query(Feedback).filter(Feedback.user_type == user_type.value).limit(limit).all()
    
    def get_feedback_by_verdict(self, db: Session, verdict: VerdictType, limit: int = 100) -> List[Feedback]:
        """Get feedback by verdict"""
        return db.query(Feedback).filter(Feedback.verdict == verdict.value).limit(limit).all()


# Global feedback service instance
feedback_service = FeedbackService()
