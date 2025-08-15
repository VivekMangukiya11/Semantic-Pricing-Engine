from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db
from app.feedback_service import feedback_service
from app.schemas import (
    FeedbackRequest,
    FeedbackResponse,
    UserType,
    VerdictType
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("/", response_model=FeedbackResponse)
async def create_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):
    """
    Submit feedback for a quote to improve system accuracy.
    
    This feedback is used to:
    - Adjust confidence scoring for similar quotes
    - Improve material selection algorithms
    - Calibrate regional pricing patterns
    - Track system accuracy over time
    """
    try:
        feedback = feedback_service.create_feedback(
            db=db,
            quote_id=str(request.quote_id),
            user_type=request.user_type,
            verdict=request.verdict,
            comment=request.comment
        )
        
        # Calculate impact analysis
        impact_analysis = {
            "material_confidence_impact": feedback.material_confidence_impact,
            "pricing_confidence_impact": feedback.pricing_confidence_impact,
            "regional_confidence_impact": feedback.regional_confidence_impact
        }
        
        return FeedbackResponse(
            feedback_id=feedback.id,
            quote_id=feedback.quote_id,
            user_type=UserType(feedback.user_type),
            verdict=VerdictType(feedback.verdict),
            comment=feedback.comment,
            created_at=feedback.created_at,
            impact_analysis=impact_analysis
        )
        
    except ValueError as e:
        logger.warning(f"Invalid feedback request: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create feedback: {str(e)}")


@router.get("/quote/{quote_id}")
async def get_feedback_by_quote(
    quote_id: str,
    db: Session = Depends(get_db)
):
    """Get all feedback for a specific quote"""
    try:
        feedback_list = feedback_service.get_feedback_by_quote_id(db, quote_id)
        return [
            {
                "feedback_id": feedback.id,
                "quote_id": feedback.quote_id,
                "user_type": feedback.user_type,
                "verdict": feedback.verdict,
                "comment": feedback.comment,
                "created_at": feedback.created_at,
                "impact_analysis": {
                    "material_confidence_impact": feedback.material_confidence_impact,
                    "pricing_confidence_impact": feedback.pricing_confidence_impact,
                    "regional_confidence_impact": feedback.regional_confidence_impact
                }
            }
            for feedback in feedback_list
        ]
    except Exception as e:
        logger.error(f"Error getting feedback by quote: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback: {str(e)}")


@router.get("/user-type/{user_type}")
async def get_feedback_by_user_type(
    user_type: UserType,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get feedback by user type (contractor or client)"""
    try:
        feedback_list = feedback_service.get_feedback_by_user_type(db, user_type, limit)
        return [
            {
                "feedback_id": feedback.id,
                "quote_id": feedback.quote_id,
                "user_type": feedback.user_type,
                "verdict": feedback.verdict,
                "comment": feedback.comment,
                "created_at": feedback.created_at,
                "impact_analysis": {
                    "material_confidence_impact": feedback.material_confidence_impact,
                    "pricing_confidence_impact": feedback.pricing_confidence_impact,
                    "regional_confidence_impact": feedback.regional_confidence_impact
                }
            }
            for feedback in feedback_list
        ]
    except Exception as e:
        logger.error(f"Error getting feedback by user type: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback: {str(e)}")


@router.get("/verdict/{verdict}")
async def get_feedback_by_verdict(
    verdict: VerdictType,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get feedback by verdict (overpriced, underpriced, accurate)"""
    try:
        feedback_list = feedback_service.get_feedback_by_verdict(db, verdict, limit)
        return [
            {
                "feedback_id": feedback.id,
                "quote_id": feedback.quote_id,
                "user_type": feedback.user_type,
                "verdict": feedback.verdict,
                "comment": feedback.comment,
                "created_at": feedback.created_at,
                "impact_analysis": {
                    "material_confidence_impact": feedback.material_confidence_impact,
                    "pricing_confidence_impact": feedback.pricing_confidence_impact,
                    "regional_confidence_impact": feedback.regional_confidence_impact
                }
            }
            for feedback in feedback_list
        ]
    except Exception as e:
        logger.error(f"Error getting feedback by verdict: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback: {str(e)}")


@router.get("/analytics/overview")
async def get_feedback_analytics(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive feedback analytics for system improvement.
    
    This endpoint provides:
    - Overall accuracy rate
    - Verdict distribution
    - User type distribution
    - Confidence impact trends
    - Regional patterns
    """
    try:
        analytics = feedback_service.get_feedback_analytics(db, days)
        return analytics
    except Exception as e:
        logger.error(f"Error getting feedback analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")


@router.get("/analytics/trends")
async def get_confidence_trends(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Get confidence trend analysis over time"""
    try:
        analytics = feedback_service.get_feedback_analytics(db, days)
        
        # Calculate trend indicators
        trends = {
            "period_days": days,
            "total_feedback": analytics["total_feedback"],
            "accuracy_rate": analytics["accuracy_rate"],
            "confidence_trends": analytics["confidence_trends"],
            "trend_analysis": {
                "system_improving": analytics["confidence_trends"]["pricing_confidence_impact"] > 0,
                "material_confidence_stable": abs(analytics["confidence_trends"]["material_confidence_impact"]) < 0.1,
                "regional_patterns_emerging": abs(analytics["confidence_trends"]["regional_confidence_impact"]) > 0.05
            }
        }
        
        return trends
    except Exception as e:
        logger.error(f"Error getting confidence trends: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get trends: {str(e)}")
