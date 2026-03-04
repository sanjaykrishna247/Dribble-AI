"""Dribble AI - Admin Router."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.database import get_db
from app.models import User, DriftScore, PlacementProbability, Risk
from app.schemas import SystemStats, StudentSummary
from app.auth import get_current_user

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/stats", response_model=SystemStats)
def get_system_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get overall system statistics."""
    total_students = db.query(User).count()

    # Get latest drift scores for each student via subquery
    from sqlalchemy import and_
    latest_drifts = db.query(
        DriftScore.user_id,
        func.max(DriftScore.date).label("max_date")
    ).group_by(DriftScore.user_id).subquery()

    drift_data = db.query(DriftScore).join(
        latest_drifts,
        and_(
            DriftScore.user_id == latest_drifts.c.user_id,
            DriftScore.date == latest_drifts.c.max_date,
        )
    ).all()

    green_count = sum(1 for d in drift_data if d.status == "green")
    yellow_count = sum(1 for d in drift_data if d.status == "yellow")
    red_count = sum(1 for d in drift_data if d.status == "red")
    avg_drift = sum(d.drift_score for d in drift_data) / max(len(drift_data), 1)

    # Avg placement probability
    latest_probs = db.query(
        PlacementProbability.user_id,
        func.max(PlacementProbability.date).label("max_date")
    ).group_by(PlacementProbability.user_id).subquery()

    prob_data = db.query(PlacementProbability).join(
        latest_probs,
        and_(
            PlacementProbability.user_id == latest_probs.c.user_id,
            PlacementProbability.date == latest_probs.c.max_date,
        )
    ).all()

    avg_prob = sum(p.probability for p in prob_data) / max(len(prob_data), 1)

    active_risks = db.query(Risk).filter(Risk.resolved == False).count()

    return SystemStats(
        total_students=total_students,
        green_count=green_count,
        yellow_count=yellow_count,
        red_count=red_count,
        avg_drift_score=round(avg_drift, 1),
        avg_placement_probability=round(avg_prob, 1),
        active_risks=active_risks,
    )


@router.get("/students", response_model=list[StudentSummary])
def get_all_students(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """List all students with summary data."""
    users = db.query(User).all()
    summaries = []
    for user in users:
        latest_drift = db.query(DriftScore).filter(
            DriftScore.user_id == user.id
        ).order_by(desc(DriftScore.date)).first()

        latest_prob = db.query(PlacementProbability).filter(
            PlacementProbability.user_id == user.id
        ).order_by(desc(PlacementProbability.date)).first()

        risk_count = db.query(Risk).filter(
            Risk.user_id == user.id, Risk.resolved == False
        ).count()

        summaries.append(StudentSummary(
            id=user.id,
            name=user.name,
            email=user.email,
            drift_score=latest_drift.drift_score if latest_drift else None,
            drift_status=latest_drift.status if latest_drift else None,
            placement_probability=latest_prob.probability if latest_prob else None,
            active_risks=risk_count,
        ))
    return summaries
