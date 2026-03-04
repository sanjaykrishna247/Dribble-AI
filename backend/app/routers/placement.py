"""Dribble AI - Placement Probability Router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import PlacementProbability, User
from app.schemas import PlacementResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/placement", tags=["Placement"])


@router.get("/{user_id}", response_model=PlacementResponse)
def get_placement_probability(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get latest placement probability for a student."""
    prob = db.query(PlacementProbability).filter(
        PlacementProbability.user_id == user_id
    ).order_by(desc(PlacementProbability.date)).first()

    if not prob:
        # Trigger calculation on demand
        from app.agents.placement_agent import PlacementProbabilityAgent
        agent = PlacementProbabilityAgent(db)
        prob = agent.predict_placement(user_id)

    if not prob:
        raise HTTPException(status_code=404, detail="Could not calculate placement probability")
    return prob
