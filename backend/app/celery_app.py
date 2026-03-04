"""Dribble AI - Celery application and background tasks."""

import logging
from celery import Celery
from celery.schedules import crontab

from app.config import settings

logger = logging.getLogger(__name__)

celery_app = Celery(
    "dribble_ai",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "daily-drift-calculation": {
            "task": "app.celery_app.daily_drift_calculation",
            "schedule": crontab(hour=0, minute=0),
        },
        "weekly-placement-update": {
            "task": "app.celery_app.weekly_placement_update",
            "schedule": crontab(hour=23, minute=0, day_of_week="sunday"),
        },
        "daily-risk-scan": {
            "task": "app.celery_app.daily_risk_scan",
            "schedule": crontab(hour=1, minute=0),
        },
        "weekly-recommendation-generation": {
            "task": "app.celery_app.weekly_recommendation_generation",
            "schedule": crontab(hour=22, minute=0, day_of_week="sunday"),
        },
        "daily-wellness-check": {
            "task": "app.celery_app.daily_wellness_check",
            "schedule": crontab(hour=2, minute=0),
        },
    },
)


def _get_db():
    from app.database import SessionLocal
    return SessionLocal()


@celery_app.task
def daily_drift_calculation():
    """Calculate drift score for all active students."""
    from app.agents.drift_agent import DriftDetectionAgent
    from app.models import User
    db = _get_db()
    try:
        agent = DriftDetectionAgent(db)
        users = db.query(User).all()
        for user in users:
            try:
                agent.calculate_drift(user.id)
            except Exception as e:
                logger.error(f"Drift calc failed for user {user.id}: {e}")
        logger.info(f"Daily drift calculation complete for {len(users)} students")
    finally:
        db.close()


@celery_app.task
def weekly_placement_update():
    """Recalculate placement probability for all students."""
    from app.agents.placement_agent import PlacementProbabilityAgent
    from app.models import User
    db = _get_db()
    try:
        agent = PlacementProbabilityAgent(db)
        users = db.query(User).all()
        for user in users:
            try:
                agent.predict_placement(user.id)
            except Exception as e:
                logger.error(f"Placement calc failed for user {user.id}: {e}")
        logger.info(f"Weekly placement update complete for {len(users)} students")
    finally:
        db.close()


@celery_app.task
def daily_risk_scan():
    """Scan for new risks for all students."""
    from app.agents.risk_agent import RiskManagementAgent
    from app.models import User
    db = _get_db()
    try:
        agent = RiskManagementAgent(db)
        users = db.query(User).all()
        for user in users:
            try:
                agent.scan_risks(user.id)
            except Exception as e:
                logger.error(f"Risk scan failed for user {user.id}: {e}")
        logger.info(f"Daily risk scan complete for {len(users)} students")
    finally:
        db.close()


@celery_app.task
def weekly_recommendation_generation():
    """Generate new weekly plans for all students."""
    from app.agents.recommendation_agent import RecommendationAgent
    from app.models import User
    db = _get_db()
    try:
        agent = RecommendationAgent(db)
        users = db.query(User).all()
        for user in users:
            try:
                agent.generate_recommendations(user.id)
            except Exception as e:
                logger.error(f"Recommendation gen failed for user {user.id}: {e}")
        logger.info(f"Weekly recommendations generated for {len(users)} students")
    finally:
        db.close()


@celery_app.task
def daily_wellness_check():
    """Check for burnout patterns for all students."""
    from app.agents.wellness_agent import WellnessMonitorAgent
    from app.models import User
    db = _get_db()
    try:
        agent = WellnessMonitorAgent(db)
        users = db.query(User).all()
        for user in users:
            try:
                agent.check_wellness(user.id)
            except Exception as e:
                logger.error(f"Wellness check failed for user {user.id}: {e}")
        logger.info(f"Daily wellness check complete for {len(users)} students")
    finally:
        db.close()
