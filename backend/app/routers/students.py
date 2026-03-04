"""Dribble AI - Student Profile Router."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import UserProfile, UserUpdate, GoalUpdate
from app.agents.resume_agent import ResumeAgent
from app.auth import get_current_user

router = APIRouter(prefix="/api/student", tags=["Students"])


@router.get("/{user_id}", response_model=UserProfile)
def get_student(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get student profile by ID."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")
    return user


@router.put("/{user_id}", response_model=UserProfile)
def update_profile(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update student profile details."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    user = current_user
    if data.name: user.name = data.name
    if data.target_role: user.target_role = data.target_role
    if data.target_companies is not None: user.target_companies = data.target_companies
    if data.placement_timeline: user.placement_timeline = data.placement_timeline
    if data.learning_style: user.learning_style = data.learning_style
    if data.github_username is not None: user.github_username = data.github_username
    if data.leetcode_username is not None: user.leetcode_username = data.leetcode_username
    if data.hackerrank_username is not None: user.hackerrank_username = data.hackerrank_username

    db.commit()
    db.refresh(user)
    return user


@router.post("/{user_id}/goals", response_model=UserProfile)
def set_goals(user_id: int, data: GoalUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Set career goals for a student."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")

    user.target_role = data.target_role
    user.target_companies = data.target_companies
    user.placement_timeline = data.placement_timeline
    db.commit()
    db.refresh(user)
    return user


@router.post("/{user_id}/resume")
async def upload_resume(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload resume and get ATS feedback."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported")

    content = await file.read()
    agent = ResumeAgent()
    result = agent.analyze_resume(content, current_user.target_role)
    
    return result
