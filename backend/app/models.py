"""Dribble AI - SQLAlchemy ORM Models."""

from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, Date,
    DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Student user model."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    target_role = Column(String(255), default="Software Engineer")
    target_companies = Column(JSON, default=[])
    placement_timeline = Column(Date, nullable=True)
    learning_style = Column(String(100), default="visual")
    notification_enabled = Column(Boolean, default=True)
    
    # New integration fields
    github_username = Column(String(100), nullable=True)
    leetcode_username = Column(String(100), nullable=True)
    hackerrank_username = Column(String(100), nullable=True)
    session_state = Column(JSON, default={"mode": "normal", "context": {}}) # For interviews
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    activities = relationship("Activity", back_populates="user", cascade="all, delete-orphan")
    drift_scores = relationship("DriftScore", back_populates="user", cascade="all, delete-orphan")
    placement_probs = relationship("PlacementProbability", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")
    risks = relationship("Risk", back_populates="user", cascade="all, delete-orphan")
    chat_history = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")
    wellness_logs = relationship("WellnessLog", back_populates="user", cascade="all, delete-orphan")


class Activity(Base):
    """Student activity log."""
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    activity_type = Column(String(50), nullable=False)  # coding, aptitude, soft_skill, industry_exposure, wellness
    date = Column(Date, nullable=False, default=date.today)
    value = Column(JSON, nullable=False, default={})
    source = Column(String(50), default="api")  # api, manual, chatbot
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="activities")


class DriftScore(Base):
    """Drift detection results."""
    __tablename__ = "drift_scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, default=date.today)
    drift_score = Column(Float, nullable=False, default=0.0)
    status = Column(String(20), default="green")  # green, yellow, red
    trend = Column(String(20), default="stable")  # improving, stable, declining
    features = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="drift_scores")


class PlacementProbability(Base):
    """Placement probability predictions."""
    __tablename__ = "placement_probabilities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, default=date.today)
    probability = Column(Float, nullable=False, default=0.0)
    confidence = Column(Float, default=0.0)
    weakness_areas = Column(JSON, default=[])
    waterfall_data = Column(JSON, default={}) # XAI data
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="placement_probs")


class Recommendation(Base):
    """Weekly recommendation plans."""
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    week_start_date = Column(Date, nullable=False)
    plan = Column(JSON, nullable=False, default={})
    status = Column(String(20), default="active")  # active, completed, skipped
    completion_percentage = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="recommendations")


class Risk(Base):
    """Risk assessment records."""
    __tablename__ = "risks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    risk_type = Column(String(50), nullable=False)  # goal_misalignment, timeline_risk, skill_gap_risk, wellness_risk
    severity = Column(String(20), nullable=False, default="low")  # low, medium, high, critical
    description = Column(Text, nullable=False)
    mitigation = Column(Text, nullable=True)
    timeline_to_resolve = Column(String(100), nullable=True)
    acknowledged = Column(Boolean, default=False)
    resolved = Column(Boolean, default=False)
    resolution_tasks = Column(JSON, default=[]) # Specific tasks to clear the risk
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="risks")


class ChatHistory(Base):
    """Chat conversation history."""
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    intent = Column(String(50), default="question")
    actions_triggered = Column(JSON, default={})
    session_mode = Column(String(50), default="normal") # normal, interview
    session_metadata = Column(JSON, default={}) # For interview scores, etc.
    sentiment = Column(String(20), nullable=True) # neutral, frustrated, positive
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="chat_history")


class WellnessLog(Base):
    """Wellness monitoring logs."""
    __tablename__ = "wellness_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, default=date.today)
    burnout_risk_score = Column(Float, default=0.0)
    activity_hours = Column(Float, default=0.0)
    stress_level = Column(Integer, nullable=True)  # 1-10 self-reported
    anomaly_detected = Column(Boolean, default=False)
    alert_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="wellness_logs")

