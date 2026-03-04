"""Dribble AI - Agent 2: Placement Probability Agent.

Predicts likelihood of placement success using heuristic scoring
based on student metrics. Falls back gracefully without trained models.
"""

import logging
from datetime import date, timedelta
from typing import Optional

import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import Activity, DriftScore, PlacementProbability, User

logger = logging.getLogger(__name__)


class PlacementProbabilityAgent:
    """Agent 2: Placement Probability prediction."""

    # Target company tiers for scoring
    COMPANY_TIERS = {
        "google": 1, "meta": 1, "amazon": 1, "apple": 1, "microsoft": 1,
        "netflix": 1, "faang": 1,
        "uber": 2, "salesforce": 2, "adobe": 2, "oracle": 2, "intuit": 2,
        "flipkart": 2, "swiggy": 2, "zomato": 2, "razorpay": 2,
    }

    def __init__(self, db: Session):
        self.db = db

    def simulate_probability(self, user_id: int, changes: dict) -> dict:
        """Simulate how changes in activity would affect probability."""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user: return {"error": "User not found"}

        features = self._gather_features(user)
        
        # Apply simulated changes
        # e.g. changes = {"coding_velocity": 5.0, "consistency_score": 90}
        sim_features = features.copy()
        for key, val in changes.items():
            if key in sim_features:
                sim_features[key] = val

        prob, waterfall = self._score_probability(sim_features, user)
        return {
            "projected_probability": round(prob, 1),
            "waterfall": waterfall,
            "delta": round(prob - self._get_latest_prob(user_id), 1)
        }

    def _get_latest_prob(self, user_id: int) -> float:
        latest = self.db.query(PlacementProbability).filter(
            PlacementProbability.user_id == user_id
        ).order_by(desc(PlacementProbability.date)).first()
        return latest.probability if latest else 50.0

    def predict_placement(self, user_id: int) -> Optional[PlacementProbability]:
        """Predict placement probability for a student."""
        logger.info(f"Predicting placement for user {user_id}")

        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None

        # Gather features
        features = self._gather_features(user)
        probability, waterfall = self._score_probability(features, user) # Updated
        confidence = self._calculate_confidence(features)
        weaknesses = self._identify_weaknesses(features)

        # Save
        entry = PlacementProbability(
            user_id=user_id,
            date=date.today(),
            probability=round(probability, 1),
            confidence=round(confidence, 1),
            weakness_areas=weaknesses,
            waterfall_data=waterfall # New field
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)

        logger.info(f"Placement probability for user {user_id}: {probability:.1f}%")
        return entry

    def _gather_features(self, user: User) -> dict:
        """Gather the 10 features for placement prediction."""
        user_id = user.id
        cutoff_90 = date.today() - timedelta(days=90)
        cutoff_30 = date.today() - timedelta(days=30)

        activities = self.db.query(Activity).filter(
            Activity.user_id == user_id,
            Activity.date >= cutoff_90,
        ).all()

        # Current drift score
        latest_drift = self.db.query(DriftScore).filter(
            DriftScore.user_id == user_id,
        ).order_by(desc(DriftScore.date)).first()
        current_drift = latest_drift.drift_score if latest_drift else 50

        # Coding velocity
        coding = [a for a in activities if a.activity_type == "coding" and a.date >= cutoff_30]
        coding_velocity = len(coding) / 4.3

        # Aptitude percentile (based on scores)
        aptitude = [a for a in activities if a.activity_type == "aptitude"]
        apt_scores = []
        for a in aptitude:
            if isinstance(a.value, dict) and "score" in a.value:
                max_s = a.value.get("max_score", 100)
                apt_scores.append(a.value["score"] / max_s * 100)
        aptitude_percentile = np.mean(apt_scores) if apt_scores else 50

        # Soft skills score
        soft_skills = [a for a in activities if a.activity_type == "soft_skill"]
        soft_skills_score = min(len(soft_skills) * 10, 100)

        # Industry exposure
        industry = [a for a in activities if a.activity_type == "industry_exposure"]
        industry_exposure_score = min(len(industry) * 12, 100)

        # Consistency
        active_dates = set(a.date for a in activities)
        consistency_score = len(active_dates) / 90 * 100

        # Months until placement
        if user.placement_timeline:
            days_left = (user.placement_timeline - date.today()).days
            months_until = max(days_left / 30, 0)
        else:
            months_until = 6

        # Company tier
        tier = 3  # default
        for company in (user.target_companies or []):
            t = self.COMPANY_TIERS.get(company.lower(), 3)
            tier = min(tier, t)

        # Project count (from industry exposure)
        projects = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "project"]
        project_count = len(projects)

        # Interview prep hours
        interview_prep = [a for a in activities if isinstance(a.value, dict) and
                          a.value.get("activity") in ("mock_interview", "interview_prep")]
        interview_prep_hours = sum(
            a.value.get("duration_minutes", 60) / 60 for a in interview_prep
            if isinstance(a.value, dict)
        )

        return {
            "current_drift_score": current_drift,
            "coding_velocity": round(coding_velocity, 2),
            "aptitude_percentile": round(aptitude_percentile, 1),
            "soft_skills_score": round(soft_skills_score, 1),
            "industry_exposure_score": round(industry_exposure_score, 1),
            "consistency_score": round(consistency_score, 1),
            "months_until_placement": round(months_until, 1),
            "target_company_tier": tier,
            "project_count": project_count,
            "interview_prep_hours": round(interview_prep_hours, 1),
        }

    def _score_probability(self, features: dict, user: User) -> tuple:
        """Calculate placement probability using ML (Random Forest) with heuristic fallback."""
        # ─── Try ML-powered prediction (local → HF Hub) ─
        try:
            from ml.model_loader import load_model
            bundle = load_model("rf_placement.pkl")
            if bundle:
                model = bundle["model"]
                feat_names = bundle["features"]
                importances = bundle["importances"]

                x = np.array([[features.get(f, 0) for f in feat_names]])
                prediction = float(model.predict(x)[0])
                prediction = max(5, min(98, prediction))

                # Build waterfall from learned feature importances
                waterfall = {}
                for fname in feat_names:
                    imp = importances.get(fname, 0)
                    contribution = round(prediction * imp, 1)
                    display_map = {
                        "current_drift_score": "drift", "coding_velocity": "coding",
                        "aptitude_percentile": "aptitude", "soft_skills_score": "soft_skills",
                        "industry_exposure_score": "industry", "consistency_score": "consistency",
                        "months_until_placement": "time", "target_company_tier": "tier",
                        "project_count": "projects", "interview_prep_hours": "interview",
                    }
                    key = display_map.get(fname, fname)
                    waterfall[key] = contribution

                logger.info(f"  [ML] Random Forest prediction={prediction:.1f}%")
                return prediction, waterfall
        except Exception as e:
            logger.warning(f"  [ML] Random Forest failed, falling back to heuristic: {e}")

        # ─── Heuristic fallback ──────────────────────
        weights = {
            "coding": 0.25, "aptitude": 0.15, "soft_skills": 0.10,
            "industry": 0.10, "consistency": 0.15, "drift": 0.15, "time": 0.10,
        }
        scores = {
            "coding": min(features["coding_velocity"] / 5 * 100, 100),
            "aptitude": features["aptitude_percentile"],
            "soft_skills": features["soft_skills_score"],
            "industry": features["industry_exposure_score"],
            "consistency": features["consistency_score"],
            "drift": max(0, 100 - features["current_drift_score"]),
        }
        months = features["months_until_placement"]
        if months >= 6: time_score = 80
        elif months >= 3: time_score = 60
        elif months >= 1: time_score = 40
        else: time_score = 20
        scores["time"] = time_score

        tier = features["target_company_tier"]
        tier_multiplier = {1: 0.8, 2: 0.9, 3: 1.0}.get(tier, 1.0)

        waterfall = {}
        total = 0
        for k, w in weights.items():
            contrib = round(scores[k] * w * tier_multiplier, 1)
            waterfall[k] = contrib
            total += contrib

        return max(5, min(98, total)), waterfall

    def _calculate_confidence(self, features: dict) -> float:
        """Calculate confidence based on data availability."""
        data_points = 0
        if features["coding_velocity"] > 0:
            data_points += 2
        if features["aptitude_percentile"] != 50:
            data_points += 2
        if features["soft_skills_score"] > 0:
            data_points += 1
        if features["industry_exposure_score"] > 0:
            data_points += 1
        if features["consistency_score"] > 20:
            data_points += 2
        if features["project_count"] > 0:
            data_points += 1
        if features["interview_prep_hours"] > 0:
            data_points += 1

        return min(data_points / 10 * 100, 95)

    def _identify_weaknesses(self, features: dict) -> list:
        """Identify top 3 weakness areas."""
        scores = {
            "Coding Practice": min(features["coding_velocity"] / 5 * 100, 100),
            "Aptitude Skills": features["aptitude_percentile"],
            "Soft Skills": features["soft_skills_score"],
            "Industry Exposure": features["industry_exposure_score"],
            "Consistency": features["consistency_score"],
            "Interview Preparation": min(features["interview_prep_hours"] / 10 * 100, 100),
        }

        sorted_scores = sorted(scores.items(), key=lambda x: x[1])
        return [name for name, score in sorted_scores[:3] if score < 70]
