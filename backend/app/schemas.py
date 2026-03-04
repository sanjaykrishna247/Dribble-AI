"""Dribble AI - Pydantic schemas for request/response validation."""

from datetime import date, datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, EmailStr


# ─── Auth Schemas ─────────────────────────────────────────

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    target_role: Optional[str] = "Software Engineer"
    target_companies: Optional[List[str]] = []
    placement_timeline: Optional[date] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: str


# ─── User Schemas ────────────────────────────────────────

class UserProfile(BaseModel):
    id: int
    name: str
    email: str
    target_role: Optional[str] = None
    target_companies: Optional[List[str]] = []
    placement_timeline: Optional[date] = None
    learning_style: Optional[str] = "visual"
    notification_enabled: bool = True
    github_username: Optional[str] = None
    leetcode_username: Optional[str] = None
    hackerrank_username: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: Optional[str] = None
    target_role: Optional[str] = None
    target_companies: Optional[List[str]] = None
    placement_timeline: Optional[date] = None
    learning_style: Optional[str] = None
    notification_enabled: Optional[bool] = None
    github_username: Optional[str] = None
    leetcode_username: Optional[str] = None
    hackerrank_username: Optional[str] = None


class GoalUpdate(BaseModel):
    target_role: str
    target_companies: List[str]
    placement_timeline: date


# ─── Activity Schemas ────────────────────────────────────

class ActivityCreate(BaseModel):
    activity_type: str  # coding, aptitude, soft_skill, industry_exposure, wellness
    date: Optional[date] = None
    value: Dict[str, Any]
    source: Optional[str] = "api"


class ActivityResponse(BaseModel):
    id: int
    user_id: int
    activity_type: str
    date: date
    value: Dict[str, Any]
    source: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Drift Schemas ───────────────────────────────────────

class DriftScoreResponse(BaseModel):
    id: int
    user_id: int
    date: date
    drift_score: float
    status: str
    trend: str
    features: Optional[Dict[str, Any]] = {}
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Placement Schemas ───────────────────────────────────

class PlacementResponse(BaseModel):
    id: int
    user_id: int
    date: date
    probability: float
    confidence: float
    weakness_areas: Optional[List[str]] = []
    waterfall_data: Optional[Dict[str, float]] = {}
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Recommendation Schemas ──────────────────────────────

class RecommendationResponse(BaseModel):
    id: int
    user_id: int
    week_start_date: date
    plan: Dict[str, Any]
    status: str
    completion_percentage: float
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationFeedback(BaseModel):
    recommendation_id: int
    completed_tasks: List[str] = []
    completion_percentage: Optional[float] = None


# ─── Risk Schemas ────────────────────────────────────────

class RiskResponse(BaseModel):
    id: int
    user_id: int
    risk_type: str
    severity: str
    description: str
    mitigation: Optional[str] = None
    timeline_to_resolve: Optional[str] = None
    acknowledged: bool
    resolved: bool
    resolution_tasks: Optional[List[Dict[str, Any]]] = []
    created_at: datetime

    class Config:
        from_attributes = True


class RiskAcknowledge(BaseModel):
    risk_ids: List[int]


class RiskTaskUpdate(BaseModel):
    risk_id: int
    task_index: int
    completed: bool


# ─── Chat Schemas ────────────────────────────────────────

class ChatMessage(BaseModel):
    message: str
    user_id: int


class ChatResponse(BaseModel):
    response: str
    intent: str
    actions_triggered: Optional[Dict[str, Any]] = {}
    session_metadata: Optional[Dict[str, Any]] = {}


class ChatHistoryResponse(BaseModel):
    id: int
    user_id: int
    message: str
    response: str
    intent: str
    actions_triggered: Optional[Dict[str, Any]] = {}
    session_mode: str = "normal"
    session_metadata: Optional[Dict[str, Any]] = {}
    sentiment: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Wellness Schemas ────────────────────────────────────

class WellnessResponse(BaseModel):
    id: int
    user_id: int
    date: date
    burnout_risk_score: float
    activity_hours: float
    stress_level: Optional[int] = None
    anomaly_detected: bool
    alert_sent: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Admin Schemas ───────────────────────────────────────

class SystemStats(BaseModel):
    total_students: int
    green_count: int
    yellow_count: int
    red_count: int
    avg_drift_score: float
    avg_placement_probability: float
    active_risks: int


class StudentSummary(BaseModel):
    id: int
    name: str
    email: str
    drift_score: Optional[float] = None
    drift_status: Optional[str] = None
    placement_probability: Optional[float] = None
    active_risks: int = 0
