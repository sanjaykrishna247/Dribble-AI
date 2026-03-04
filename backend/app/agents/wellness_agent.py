"""Dribble AI - Agent 6: Wellness Monitoring Agent.

Prevents burnout and maintains mental health using anomaly detection.
"""

import logging
from datetime import date, timedelta
from collections import Counter

import numpy as np
from sqlalchemy.orm import Session

from app.models import Activity, WellnessLog, User

logger = logging.getLogger(__name__)


class WellnessMonitorAgent:
    """Agent 6: Burnout detection and wellness monitoring."""

    OVERWORK_THRESHOLD_HOURS = 8
    OVERWORK_CONSECUTIVE_DAYS = 7
    DISENGAGEMENT_DROP_PCT = 0.6

    def __init__(self, db: Session):
        self.db = db

    def check_wellness(self, user_id: int) -> WellnessLog:
        """Run wellness check for a student."""
        logger.info(f"Wellness check for user {user_id}")

        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None

        features = self._extract_features(user_id)
        burnout_score = self._compute_burnout_score(features)
        anomaly = burnout_score > 70

        entry = WellnessLog(
            user_id=user_id,
            date=date.today(),
            burnout_risk_score=round(burnout_score, 1),
            activity_hours=features.get("avg_daily_hours", 0),
            anomaly_detected=anomaly,
            alert_sent=anomaly,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)

        if anomaly:
            logger.warning(f"BURNOUT ALERT for user {user_id}: score={burnout_score:.1f}")

        return entry

    def _extract_features(self, user_id: int) -> dict:
        """Extract wellness features from activity patterns."""
        cutoff_14 = date.today() - timedelta(days=14)
        activities = self.db.query(Activity).filter(
            Activity.user_id == user_id,
            Activity.date >= cutoff_14,
        ).all()

        daily_counts = Counter(a.date for a in activities)
        counts = list(daily_counts.values()) if daily_counts else [0]

        # Estimate hours (assume ~30min per activity)
        daily_hours = {d: c * 0.5 for d, c in daily_counts.items()}
        hours_list = list(daily_hours.values()) if daily_hours else [0]

        # Weekend activity
        weekend_acts = sum(1 for a in activities if a.date.weekday() >= 5)
        total_acts = len(activities) if activities else 1

        # Late night proxy (not available directly, estimate from volume)
        high_volume_days = sum(1 for c in counts if c > 10)

        # Consecutive active days
        consecutive = 0
        max_consecutive = 0
        for i in range(14):
            d = date.today() - timedelta(days=i)
            if daily_counts.get(d, 0) > 0:
                consecutive += 1
                max_consecutive = max(max_consecutive, consecutive)
            else:
                consecutive = 0

        return {
            "avg_daily_hours": round(np.mean(hours_list), 1),
            "activity_variance": round(np.std(counts), 2),
            "weekend_activity_ratio": round(weekend_acts / max(total_acts, 1), 2),
            "high_volume_days": high_volume_days,
            "consecutive_active_days": max_consecutive,
            "total_activities_14d": len(activities),
            "max_daily_count": max(counts) if counts else 0,
        }

    def _compute_burnout_score(self, features: dict) -> float:
        """Compute burnout risk score (0-100)."""
        score = 0

        # Overwork indicators
        if features["avg_daily_hours"] > 6:
            score += 25
        elif features["avg_daily_hours"] > 4:
            score += 10

        # No rest days
        if features["consecutive_active_days"] >= 10:
            score += 25
        elif features["consecutive_active_days"] >= 7:
            score += 15

        # High variance (erratic patterns)
        if features["activity_variance"] > 5:
            score += 15
        elif features["activity_variance"] > 3:
            score += 8

        # Weekend overwork
        if features["weekend_activity_ratio"] > 0.4:
            score += 10

        # Extreme volume days
        if features["high_volume_days"] >= 5:
            score += 20
        elif features["high_volume_days"] >= 3:
            score += 10

        # Very low activity (disengagement)
        if features["total_activities_14d"] < 5:
            score += 15

        return min(score, 100)
