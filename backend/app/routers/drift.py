"""Dribble AI - Drift Score Router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import DriftScore, User
from app.schemas import DriftScoreResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/drift", tags=["Drift Detection"])


@router.get("/{user_id}", response_model=DriftScoreResponse)
def get_drift_score(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get the latest drift score for a student."""
    score = db.query(DriftScore).filter(
        DriftScore.user_id == user_id
    ).order_by(desc(DriftScore.date)).first()

    if not score:
        raise HTTPException(status_code=404, detail="No drift score found. Run drift calculation first.")
    return score


@router.get("/{user_id}/history", response_model=list[DriftScoreResponse])
def get_drift_history(user_id: int, days: int = 90, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get drift score history for a student (last N days)."""
    from datetime import date as dt_date, timedelta
    cutoff = dt_date.today() - timedelta(days=days)

    scores = db.query(DriftScore).filter(
        DriftScore.user_id == user_id,
        DriftScore.date >= cutoff,
    ).order_by(DriftScore.date.asc()).all()

    return scores


@router.get("/{user_id}/trigger")
def trigger_drift_calculation(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Manually trigger drift score recalculation for a student."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")

    from app.agents.drift_agent import DriftDetectionAgent
    agent = DriftDetectionAgent(db)
    result = agent.calculate_drift(user_id)

    return {"message": "Drift recalculated", "drift_score": result.drift_score, "status": result.status}
