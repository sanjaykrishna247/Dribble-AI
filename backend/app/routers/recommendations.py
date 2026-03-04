"""Dribble AI - Recommendations Router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import Recommendation, User
from app.schemas import RecommendationResponse, RecommendationFeedback
from app.auth import get_current_user

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.get("/{user_id}", response_model=list[RecommendationResponse])
def get_recommendations(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get current and recent recommendations for a student."""
    recs = db.query(Recommendation).filter(
        Recommendation.user_id == user_id,
    ).order_by(desc(Recommendation.week_start_date)).limit(4).all()

    if not recs:
        # Generate on demand
        from app.agents.recommendation_agent import RecommendationAgent
        agent = RecommendationAgent(db)
        rec = agent.generate_recommendations(user_id)
        if rec:
            recs = [rec]

    return recs


@router.post("/{user_id}/feedback")
def submit_feedback(user_id: int, data: RecommendationFeedback, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Mark recommendation tasks as completed."""
    rec = db.query(Recommendation).filter(Recommendation.id == data.recommendation_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    if rec.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if data.completion_percentage is not None:
        rec.completion_percentage = data.completion_percentage
    if data.completion_percentage and data.completion_percentage >= 100:
        rec.status = "completed"

    # Store completed tasks in plan
    plan = rec.plan or {}
    plan["completed_tasks"] = data.completed_tasks
    rec.plan = plan

    db.commit()
    db.refresh(rec)
    return {"message": "Feedback recorded", "completion_percentage": rec.completion_percentage}
