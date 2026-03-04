"""Dribble AI - Risk Management Router."""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import Risk, User
from app.schemas import RiskResponse, RiskAcknowledge, RiskTaskUpdate
from app.auth import get_current_user
from app.agents.risk_agent import RiskManagementAgent
from typing import Dict, Any, List

router = APIRouter(prefix="/api/risk", tags=["Risk Management"])


@router.get("/{user_id}", response_model=list[RiskResponse])
def get_risks(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get all current (unresolved) risks for a student."""
    risks = db.query(Risk).filter(
        Risk.user_id == user_id,
        Risk.resolved == False,
    ).order_by(desc(Risk.created_at)).all()

    if not risks:
        # Trigger risk scan on demand
        from app.agents.risk_agent import RiskManagementAgent
        agent = RiskManagementAgent(db)
        risks = agent.scan_risks(user_id)

    return risks


@router.get("/{user_id}/history", response_model=list[RiskResponse])
def get_risk_history(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get full risk history for a student."""
    return db.query(Risk).filter(
        Risk.user_id == user_id,
    ).order_by(desc(Risk.created_at)).limit(200).all()


@router.post("/{user_id}/acknowledge")
def acknowledge_risks(user_id: int, data: RiskAcknowledge, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Acknowledge risks (student has seen them)."""
    updated = 0
    for risk_id in data.risk_ids:
        risk = db.query(Risk).filter(Risk.id == risk_id, Risk.user_id == user_id).first()
        if risk:
            risk.acknowledged = True
            updated += 1
    db.commit()
    return {"message": f"{updated} risks acknowledged"}


@router.get("/{user_id}/calendar")
def download_intervention_calendar(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download intervention calendar for high-priority risks."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    from app.agents.risk_agent import RiskManagementAgent
    agent = RiskManagementAgent(db)
    ics_content = agent.generate_intervention_calendar(user_id)
    
    if not ics_content:
        raise HTTPException(status_code=404, detail="No high-priority risks requiring intervention")
        
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": f"attachment; filename=dribble_intervention_{user_id}.ics"}
    )
@router.post("/{user_id}/simulate")
def simulate_risk_impact(
    user_id: int,
    changes: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Simulate how activity changes affect placement probability."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    from app.agents.placement_agent import PlacementProbabilityAgent
    agent = PlacementProbabilityAgent(db)
    return agent.simulate_probability(user_id, changes)


@router.post("/{user_id}/resolve-task")
def update_resolution_task(
    user_id: int,
    data: RiskTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark a resolution task as completed."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    risk = db.query(Risk).filter(Risk.id == data.risk_id, Risk.user_id == user_id).first()
    if not risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    tasks = list(risk.resolution_tasks)
    if data.task_index < 0 or data.task_index >= len(tasks):
        raise HTTPException(status_code=400, detail="Invalid task index")
    
    tasks[data.task_index]["completed"] = data.completed
    risk.resolution_tasks = tasks
    
    # Auto-resolve if all tasks are done AND there is at least one task
    if tasks and all(t.get("completed", False) for t in tasks):
        risk.resolved = True
        
    db.commit()
    return {"message": "Task updated", "risk_resolved": risk.resolved}


@router.get("/{user_id}/summary")
def get_risk_summary(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get high-level risk summary for sidebar and dashboard."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    agent = RiskManagementAgent(db)
    return agent.get_risk_summary(user_id)


@router.get("/{user_id}/benchmark")
def get_benchmark(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    agent = RiskManagementAgent(db)
    return agent.get_peer_benchmark(user_id)


@router.get("/{user_id}/readiness")
def get_readiness(
    user_id: int,
    company: str = "Google",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    agent = RiskManagementAgent(db)
    return agent.get_company_readiness(user_id, company)
