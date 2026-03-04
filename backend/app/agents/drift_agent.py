"""Dribble AI - Agent 1: Drift Detection Agent.

Detects when students are falling behind their expected learning trajectory.
Uses statistical analysis on activity features over 90-day windows.
"""

import logging
from datetime import date, timedelta
from typing import Optional

import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Activity, DriftScore, User

logger = logging.getLogger(__name__)


class DriftDetectionAgent:
    """Agent 1: Drift Detection using statistical feature engineering."""

    def __init__(self, db: Session):
        self.db = db

    def calculate_drift(self, user_id: int) -> Optional[DriftScore]:
        """Calculate the drift score for a student based on recent activity."""
        logger.info(f"Calculating drift for user {user_id}")

        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.warning(f"User {user_id} not found")
            return None

        # Fetch last 90 days of activity
        cutoff = date.today() - timedelta(days=90)
        activities = self.db.query(Activity).filter(
            Activity.user_id == user_id,
            Activity.date >= cutoff,
        ).order_by(Activity.date.asc()).all()

        # Extract features
        features = self._extract_features(activities, user)

        # Calculate drift score (0-100, higher = more drift = worse)
        drift_score = self._compute_drift_score(features)

        # Determine status
        if drift_score <= 30:
            status = "green"
        elif drift_score <= 50:
            status = "yellow"
        else:
            status = "red"

        # Determine trend by comparing with previous scores
        trend = self._compute_trend(user_id)

        # Save to database
        drift_entry = DriftScore(
            user_id=user_id,
            date=date.today(),
            drift_score=round(drift_score, 1),
            status=status,
            trend=trend,
            features=features,
        )
        self.db.add(drift_entry)
        self.db.commit()
        self.db.refresh(drift_entry)

        logger.info(f"Drift for user {user_id}: {drift_score:.1f}% ({status}, {trend})")
        return drift_entry

    def _extract_features(self, activities: list, user: User) -> dict:
        """Extract 15 engagement features from activity data."""
        today = date.today()
        days_90 = timedelta(days=90)
        days_30 = timedelta(days=30)
        days_7 = timedelta(days=7)

        # Categorize activities
        coding = [a for a in activities if a.activity_type == "coding"]
        aptitude = [a for a in activities if a.activity_type == "aptitude"]
        soft_skill = [a for a in activities if a.activity_type == "soft_skill"]
        industry = [a for a in activities if a.activity_type == "industry_exposure"]
        wellness = [a for a in activities if a.activity_type == "wellness"]

        # Recent activities (last 30 days)
        cutoff_30 = today - days_30
        recent_coding = [a for a in coding if a.date >= cutoff_30]
        recent_aptitude = [a for a in aptitude if a.date >= cutoff_30]

        # 1. Coding velocity (problems per week, last 30 days)
        coding_velocity = len(recent_coding) / 4.3 if recent_coding else 0

        # 2. Consistency score (how many unique active days / total days)
        active_dates = set(a.date for a in activities)
        total_days = max((today - (today - days_90)).days, 1)
        consistency_score = len(active_dates) / min(total_days, 90) * 100

        # 3. Skill breadth (unique topics/types covered)
        topics = set()
        for a in activities:
            if isinstance(a.value, dict):
                topics.add(a.value.get("difficulty", ""))
                topics.add(a.value.get("topic", ""))
                topics.add(a.value.get("platform", ""))
        topics.discard("")
        skill_breadth = min(len(topics), 20)

        # 4. Difficulty progression (% medium/hard problems)
        difficulty_counts = {"easy": 0, "medium": 0, "hard": 0}
        for a in coding:
            if isinstance(a.value, dict):
                diff = a.value.get("difficulty", "easy").lower()
                if diff in difficulty_counts:
                    difficulty_counts[diff] += 1
        total_problems = sum(difficulty_counts.values())
        difficulty_progression = ((difficulty_counts["medium"] + difficulty_counts["hard"]) / max(total_problems, 1)) * 100

        # 5. Aptitude average (rolling 30-day)
        apt_scores = []
        for a in recent_aptitude:
            if isinstance(a.value, dict) and "score" in a.value:
                max_s = a.value.get("max_score", 100)
                apt_scores.append(a.value["score"] / max_s * 100)
        aptitude_avg = np.mean(apt_scores) if apt_scores else 50

        # 6. Aptitude trend (improvement over time)
        if len(apt_scores) >= 2:
            half = len(apt_scores) // 2
            first_half = np.mean(apt_scores[:half])
            second_half = np.mean(apt_scores[half:])
            aptitude_trend = second_half - first_half
        else:
            aptitude_trend = 0

        # 7. Soft skills score
        soft_skills_score = min(len(soft_skill) * 10, 100)

        # 8. Leadership index
        leadership_activities = [a for a in activities if isinstance(a.value, dict) and
                                 a.value.get("activity", "").lower() in ("leadership", "organization", "mentoring")]
        leadership_index = min(len(leadership_activities) * 15, 100)

        # 9. Communication score
        comm_activities = [a for a in soft_skill if isinstance(a.value, dict) and
                           a.value.get("activity", "").lower() in ("presentation", "discussion", "debate", "interview")]
        communication_score = min(len(comm_activities) * 12, 100)

        # 10. GitHub activity (commits proxy)
        github_commits = sum(1 for a in coding if isinstance(a.value, dict) and a.value.get("platform") == "github")
        github_activity = min(github_commits / 4.3, 30)  # per week, cap at 30

        # 11. Internship status
        internship_status = 1 if any(isinstance(a.value, dict) and a.value.get("activity") == "internship" for a in industry) else 0

        # 12. Certification count
        certs = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "certification"]
        certification_count = len(certs)

        # 13. Hackathon participation
        hackathons = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "hackathon"]
        hackathon_participation = len(hackathons)

        # 14. Wellness score
        wellness_scores = [a.value.get("score", 7) for a in wellness if isinstance(a.value, dict)]
        wellness_score = np.mean(wellness_scores) if wellness_scores else 7

        # 15. Engagement index (workshops, seminars)
        engagement_events = [a for a in industry if isinstance(a.value, dict) and
                             a.value.get("activity") in ("workshop", "seminar", "webinar")]
        engagement_index = min(len(engagement_events) * 8, 100)

        return {
            "coding_velocity": round(coding_velocity, 2),
            "consistency_score": round(consistency_score, 1),
            "skill_breadth": skill_breadth,
            "difficulty_progression": round(difficulty_progression, 1),
            "aptitude_avg": round(aptitude_avg, 1),
            "aptitude_trend": round(aptitude_trend, 1),
            "soft_skills_score": round(soft_skills_score, 1),
            "leadership_index": round(leadership_index, 1),
            "communication_score": round(communication_score, 1),
            "github_activity": round(github_activity, 1),
            "internship_status": internship_status,
            "certification_count": certification_count,
            "hackathon_participation": hackathon_participation,
            "wellness_score": round(wellness_score, 1),
            "engagement_index": round(engagement_index, 1),
        }

    def _compute_drift_score(self, features: dict) -> float:
        """Compute drift score using ML (Isolation Forest) with heuristic fallback."""
        # ─── Try ML-powered scoring (local → HF Hub) ─
        try:
            from ml.model_loader import load_model
            bundle = load_model("iforest_drift.pkl")
            if bundle:
                model = bundle["model"]
                scaler = bundle["scaler"]
                feat_names = bundle["features"]

                x = np.array([[features.get(f, 0) for f in feat_names]])
                x_scaled = scaler.transform(x)
                anomaly_score = -model.score_samples(x_scaled)[0]

                drift = min(100, max(0, anomaly_score * 60 + 45))
                logger.info(f"  [ML] Isolation Forest drift={drift:.1f} (anomaly_score={anomaly_score:.3f})")
                return drift
        except Exception as e:
            logger.warning(f"  [ML] Isolation Forest failed, falling back to heuristic: {e}")

        # ─── Heuristic fallback ──────────────────────
        weights = {
            "coding_velocity": 0.20,
            "consistency_score": 0.15,
            "difficulty_progression": 0.10,
            "aptitude_avg": 0.12,
            "soft_skills_score": 0.08,
            "skill_breadth": 0.08,
            "engagement_index": 0.07,
            "wellness_score": 0.05,
            "communication_score": 0.05,
            "github_activity": 0.04,
            "hackathon_participation": 0.03,
            "certification_count": 0.03,
        }

        normalized = {
            "coding_velocity": min(features["coding_velocity"] / 5 * 100, 100),
            "consistency_score": features["consistency_score"],
            "difficulty_progression": features["difficulty_progression"],
            "aptitude_avg": features["aptitude_avg"],
            "soft_skills_score": features["soft_skills_score"],
            "skill_breadth": features["skill_breadth"] / 15 * 100,
            "engagement_index": features["engagement_index"],
            "wellness_score": features["wellness_score"] / 10 * 100,
            "communication_score": features["communication_score"],
            "github_activity": min(features["github_activity"] / 10 * 100, 100),
            "hackathon_participation": min(features["hackathon_participation"] / 3 * 100, 100),
            "certification_count": min(features["certification_count"] / 3 * 100, 100),
        }

        readiness = sum(normalized.get(k, 50) * w for k, w in weights.items())
        drift = max(0, min(100, 100 - readiness))
        return drift

    def _compute_trend(self, user_id: int) -> str:
        """Determine if drift is improving, stable, or declining."""
        recent = self.db.query(DriftScore).filter(
            DriftScore.user_id == user_id,
        ).order_by(DriftScore.date.desc()).limit(7).all()

        if len(recent) < 2:
            return "stable"

        scores = [r.drift_score for r in reversed(recent)]
        if len(scores) >= 3:
            first_half = np.mean(scores[:len(scores)//2])
            second_half = np.mean(scores[len(scores)//2:])
            diff = second_half - first_half
            if diff < -3:
                return "improving"
            elif diff > 3:
                return "declining"
        return "stable"
