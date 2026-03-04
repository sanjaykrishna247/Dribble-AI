"""Dribble AI - Activity Logging Router."""

from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Activity, User
from app.schemas import ActivityCreate, ActivityResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/activity", tags=["Activities"])


@router.post("/log", response_model=ActivityResponse)
def log_activity(data: ActivityCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Log a new student activity."""
    activity = Activity(
        user_id=current_user.id,
        activity_type=data.activity_type,
        date=data.date or date.today(),
        value=data.value,
        source=data.source or "api",
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@router.get("/{user_id}", response_model=list[ActivityResponse])
def get_activities(
    user_id: int,
    activity_type: Optional[str] = None,
    days: int = Query(default=90, le=365),
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get activity history for a student."""
    from datetime import timedelta
    cutoff = date.today() - timedelta(days=days)

    query = db.query(Activity).filter(
        Activity.user_id == user_id,
        Activity.date >= cutoff,
    )
    if activity_type:
        query = query.filter(Activity.activity_type == activity_type)

    return query.order_by(Activity.date.desc()).limit(limit).all()


@router.delete("/{activity_id}")
def delete_activity(activity_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete an activity entry."""
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    if activity.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    db.delete(activity)
    db.commit()
    return {"message": "Activity deleted"}
