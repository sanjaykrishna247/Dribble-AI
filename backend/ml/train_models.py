"""Dribble AI - ML Model Training Script.

Trains 3 models from seed/activity data:
  1. Random Forest Regressor  → Placement probability prediction
  2. Isolation Forest         → Drift anomaly detection
  3. K-Means (k=3)            → Peer clustering (at-risk / on-track / excelling)

Run: python -m ml.train_models
"""

import os
import sys
import logging
import numpy as np
import joblib
from datetime import date, timedelta

from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import User, Activity, DriftScore, PlacementProbability

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

# ─── Feature Names (must match agent extraction order) ────
DRIFT_FEATURES = [
    "coding_velocity", "consistency_score", "skill_breadth",
    "difficulty_progression", "aptitude_avg", "aptitude_trend",
    "soft_skills_score", "leadership_index", "communication_score",
    "github_activity", "internship_status", "certification_count",
    "hackathon_participation", "wellness_score", "engagement_index",
]

PLACEMENT_FEATURES = [
    "current_drift_score", "coding_velocity", "aptitude_percentile",
    "soft_skills_score", "industry_exposure_score", "consistency_score",
    "months_until_placement", "target_company_tier",
    "project_count", "interview_prep_hours",
]


def extract_drift_features(db, user) -> dict:
    """Extract 15 drift features for a user (mirrors DriftDetectionAgent._extract_features)."""
    today = date.today()
    cutoff_90 = today - timedelta(days=90)
    cutoff_30 = today - timedelta(days=30)

    activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.date >= cutoff_90,
    ).all()

    coding = [a for a in activities if a.activity_type == "coding"]
    aptitude = [a for a in activities if a.activity_type == "aptitude"]
    soft_skill = [a for a in activities if a.activity_type == "soft_skill"]
    industry = [a for a in activities if a.activity_type == "industry_exposure"]
    wellness = [a for a in activities if a.activity_type == "wellness"]

    recent_coding = [a for a in coding if a.date >= cutoff_30]
    recent_aptitude = [a for a in aptitude if a.date >= cutoff_30]

    # 1. Coding velocity
    coding_velocity = len(recent_coding) / 4.3 if recent_coding else 0

    # 2. Consistency
    active_dates = set(a.date for a in activities)
    consistency_score = len(active_dates) / 90 * 100

    # 3. Skill breadth
    topics = set()
    for a in activities:
        if isinstance(a.value, dict):
            for key in ("difficulty", "topic", "platform"):
                v = a.value.get(key, "")
                if v:
                    topics.add(v)
    skill_breadth = min(len(topics), 20)

    # 4. Difficulty progression
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    for a in coding:
        if isinstance(a.value, dict):
            d = a.value.get("difficulty", "easy").lower()
            if d in diff_counts:
                diff_counts[d] += 1
    total_p = sum(diff_counts.values())
    difficulty_progression = ((diff_counts["medium"] + diff_counts["hard"]) / max(total_p, 1)) * 100

    # 5-6. Aptitude
    apt_scores = []
    for a in recent_aptitude:
        if isinstance(a.value, dict) and "score" in a.value:
            max_s = a.value.get("max_score", 100)
            apt_scores.append(a.value["score"] / max_s * 100)
    aptitude_avg = float(np.mean(apt_scores)) if apt_scores else 50.0
    if len(apt_scores) >= 2:
        half = len(apt_scores) // 2
        aptitude_trend = float(np.mean(apt_scores[half:]) - np.mean(apt_scores[:half]))
    else:
        aptitude_trend = 0.0

    # 7-9. Soft skills, leadership, communication
    soft_skills_score = min(len(soft_skill) * 10, 100)
    leadership_activities = [a for a in activities if isinstance(a.value, dict) and
                             a.value.get("activity", "").lower() in ("leadership", "organization", "mentoring")]
    leadership_index = min(len(leadership_activities) * 15, 100)
    comm_activities = [a for a in soft_skill if isinstance(a.value, dict) and
                       a.value.get("activity", "").lower() in ("presentation", "discussion", "debate", "interview")]
    communication_score = min(len(comm_activities) * 12, 100)

    # 10. GitHub activity
    github_commits = sum(1 for a in coding if isinstance(a.value, dict) and a.value.get("platform") == "github")
    github_activity = min(github_commits / 4.3, 30)

    # 11-13. Industry exposure
    internship_status = 1 if any(isinstance(a.value, dict) and a.value.get("activity") == "internship" for a in industry) else 0
    certs = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "certification"]
    certification_count = len(certs)
    hackathons = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "hackathon"]
    hackathon_participation = len(hackathons)

    # 14-15. Wellness, engagement
    wellness_scores = [a.value.get("score", 7) for a in wellness if isinstance(a.value, dict)]
    wellness_score = float(np.mean(wellness_scores)) if wellness_scores else 7.0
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
        "soft_skills_score": soft_skills_score,
        "leadership_index": leadership_index,
        "communication_score": communication_score,
        "github_activity": round(github_activity, 2),
        "internship_status": internship_status,
        "certification_count": certification_count,
        "hackathon_participation": hackathon_participation,
        "wellness_score": round(wellness_score, 1),
        "engagement_index": engagement_index,
    }


def extract_placement_features(db, user) -> dict:
    """Extract 10 placement features for a user (mirrors PlacementProbabilityAgent._gather_features)."""
    from sqlalchemy import desc
    cutoff_90 = date.today() - timedelta(days=90)
    cutoff_30 = date.today() - timedelta(days=30)

    activities = db.query(Activity).filter(
        Activity.user_id == user.id,
        Activity.date >= cutoff_90,
    ).all()

    # Current drift
    latest_drift = db.query(DriftScore).filter(
        DriftScore.user_id == user.id,
    ).order_by(desc(DriftScore.date)).first()
    current_drift = latest_drift.drift_score if latest_drift else 50

    # Coding velocity
    coding = [a for a in activities if a.activity_type == "coding" and a.date >= cutoff_30]
    coding_velocity = len(coding) / 4.3

    # Aptitude
    aptitude = [a for a in activities if a.activity_type == "aptitude"]
    apt_scores = []
    for a in aptitude:
        if isinstance(a.value, dict) and "score" in a.value:
            max_s = a.value.get("max_score", 100)
            apt_scores.append(a.value["score"] / max_s * 100)
    aptitude_percentile = float(np.mean(apt_scores)) if apt_scores else 50.0

    # Soft skills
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
    COMPANY_TIERS = {
        "google": 1, "meta": 1, "amazon": 1, "apple": 1, "microsoft": 1,
        "netflix": 1, "flipkart": 2, "razorpay": 2, "swiggy": 2,
        "qualcomm": 2, "intel": 2, "samsung": 2,
    }
    tier = 3
    for company in (user.target_companies or []):
        t = COMPANY_TIERS.get(company.lower(), 3)
        tier = min(tier, t)

    # Projects
    projects = [a for a in industry if isinstance(a.value, dict) and a.value.get("activity") == "project"]
    project_count = len(projects)

    # Interview prep
    interview_prep = [a for a in activities if isinstance(a.value, dict) and
                      a.value.get("activity") in ("mock_interview", "interview_prep")]
    interview_prep_hours = sum(
        a.value.get("duration_minutes", 60) / 60 for a in interview_prep
        if isinstance(a.value, dict)
    )

    return {
        "current_drift_score": round(current_drift, 1),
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


def generate_synthetic_targets(drift_features_list: list, placement_features_list: list):
    """Generate target labels from the feature distributions.
    
    For placement: use the same weighted formula the current agent uses,
    so the Random Forest learns to replicate and generalize it.
    
    For drift: the Isolation Forest is unsupervised (no labels needed).
    """
    placement_targets = []
    for feat in placement_features_list:
        # Replicate the current heuristic to generate training labels
        weights = {
            "coding": 0.25, "aptitude": 0.15, "soft_skills": 0.10,
            "industry": 0.10, "consistency": 0.15, "drift": 0.15, "time": 0.10,
        }
        scores = {
            "coding": min(feat["coding_velocity"] / 5 * 100, 100),
            "aptitude": feat["aptitude_percentile"],
            "soft_skills": feat["soft_skills_score"],
            "industry": feat["industry_exposure_score"],
            "consistency": feat["consistency_score"],
            "drift": max(0, 100 - feat["current_drift_score"]),
        }
        months = feat["months_until_placement"]
        if months >= 6: scores["time"] = 80
        elif months >= 3: scores["time"] = 60
        elif months >= 1: scores["time"] = 40
        else: scores["time"] = 20

        tier = feat["target_company_tier"]
        tier_mult = {1: 0.8, 2: 0.9, 3: 1.0}.get(tier, 1.0)
        total = sum(scores[k] * w * tier_mult for k, w in weights.items())
        placement_targets.append(max(5, min(98, total)))

    return placement_targets


def augment_data(features_list: list, feature_names: list, n_augmented=50):
    """Augment the small seed dataset by adding noisy variations.
    
    Each original sample generates n_augmented//len(features_list) variations
    with Gaussian noise (5-15% std dev).
    """
    augmented = []
    per_sample = max(n_augmented // len(features_list), 10)

    for feat in features_list:
        vec = [feat[name] for name in feature_names]
        for _ in range(per_sample):
            noisy = []
            for v in vec:
                if v == 0:
                    noisy.append(abs(np.random.normal(0, 0.5)))
                else:
                    noise_std = abs(v) * np.random.uniform(0.05, 0.15)
                    noisy.append(max(0, v + np.random.normal(0, noise_std)))
            augmented.append({name: round(val, 2) for name, val in zip(feature_names, noisy)})

    return augmented


def train():
    """Main training pipeline."""
    os.makedirs(MODEL_DIR, exist_ok=True)
    db = SessionLocal()

    try:
        users = db.query(User).all()
        if not users:
            logger.error("No users found. Run seed_data.py first.")
            return

        logger.info(f"Found {len(users)} users. Extracting features...")

        # ─── Extract features ────────────────────
        drift_features_list = []
        placement_features_list = []

        for user in users:
            df = extract_drift_features(db, user)
            pf = extract_placement_features(db, user)
            drift_features_list.append(df)
            placement_features_list.append(pf)
            logger.info(f"  {user.name}: drift_features={len(df)} placement_features={len(pf)}")

        # ─── Augment data ────────────────────────
        logger.info("Augmenting dataset...")
        aug_drift = augment_data(drift_features_list, DRIFT_FEATURES, n_augmented=100)
        aug_placement = augment_data(placement_features_list, PLACEMENT_FEATURES, n_augmented=100)

        all_drift = drift_features_list + aug_drift
        all_placement = placement_features_list + aug_placement
        logger.info(f"  Drift samples: {len(all_drift)}, Placement samples: {len(all_placement)}")

        # Convert to numpy arrays
        X_drift = np.array([[f[name] for name in DRIFT_FEATURES] for f in all_drift])
        X_placement = np.array([[f[name] for name in PLACEMENT_FEATURES] for f in all_placement])

        # ─── 1. Random Forest Regressor (Placement) ──
        logger.info("Training Random Forest Regressor...")
        y_placement = generate_synthetic_targets(all_drift, all_placement)
        y_placement = np.array(y_placement)

        rf = RandomForestRegressor(
            n_estimators=100,
            max_depth=8,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        )
        rf.fit(X_placement, y_placement)

        # Feature importance
        importances = dict(zip(PLACEMENT_FEATURES, rf.feature_importances_))
        sorted_imp = sorted(importances.items(), key=lambda x: x[1], reverse=True)
        logger.info("  Feature importance (top 5):")
        for name, imp in sorted_imp[:5]:
            logger.info(f"    {name}: {imp:.3f}")

        rf_path = os.path.join(MODEL_DIR, "rf_placement.pkl")
        joblib.dump({"model": rf, "features": PLACEMENT_FEATURES, "importances": importances}, rf_path)
        logger.info(f"  ✅ Saved: {rf_path}")

        # ─── 2. Isolation Forest (Drift Anomaly) ─────
        logger.info("Training Isolation Forest...")
        scaler_drift = StandardScaler()
        X_drift_scaled = scaler_drift.fit_transform(X_drift)

        iforest = IsolationForest(
            n_estimators=100,
            contamination=0.15,  # ~15% of students are "drifting"
            random_state=42,
            n_jobs=-1,
        )
        iforest.fit(X_drift_scaled)

        iforest_path = os.path.join(MODEL_DIR, "iforest_drift.pkl")
        joblib.dump({"model": iforest, "scaler": scaler_drift, "features": DRIFT_FEATURES}, iforest_path)
        logger.info(f"  ✅ Saved: {iforest_path}")

        # ─── 3. K-Means Clustering (Peers) ───────────
        logger.info("Training K-Means Clustering...")
        # Combine drift + placement features for richer clustering
        X_combined = np.hstack([X_drift, X_placement])
        scaler_combined = StandardScaler()
        X_combined_scaled = scaler_combined.fit_transform(X_combined)

        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        kmeans.fit(X_combined_scaled)

        # Label the clusters by their centroid average
        centroids = kmeans.cluster_centers_
        cluster_scores = np.mean(centroids, axis=1)
        label_map = {}
        sorted_clusters = np.argsort(cluster_scores)
        label_map[int(sorted_clusters[0])] = "at_risk"
        label_map[int(sorted_clusters[1])] = "on_track"
        label_map[int(sorted_clusters[2])] = "excelling"

        kmeans_path = os.path.join(MODEL_DIR, "kmeans_peers.pkl")
        joblib.dump({
            "model": kmeans,
            "scaler": scaler_combined,
            "drift_features": DRIFT_FEATURES,
            "placement_features": PLACEMENT_FEATURES,
            "label_map": label_map,
        }, kmeans_path)
        logger.info(f"  ✅ Saved: {kmeans_path}")

        # ─── Summary ─────────────────────────────────
        logger.info("\n" + "=" * 50)
        logger.info("🤖 ML Training Complete!")
        logger.info(f"  Models saved to: {MODEL_DIR}")
        logger.info(f"  - rf_placement.pkl   ({os.path.getsize(rf_path) / 1024:.0f} KB)")
        logger.info(f"  - iforest_drift.pkl  ({os.path.getsize(iforest_path) / 1024:.0f} KB)")
        logger.info(f"  - kmeans_peers.pkl   ({os.path.getsize(kmeans_path) / 1024:.0f} KB)")

        # Predict for original users as sanity check
        logger.info("\n📊 Sanity Check - Predictions for seed users:")
        for i, user in enumerate(users):
            x_p = np.array([[placement_features_list[i][name] for name in PLACEMENT_FEATURES]])
            pred_placement = rf.predict(x_p)[0]

            x_d = scaler_drift.transform(np.array([[drift_features_list[i][name] for name in DRIFT_FEATURES]]))
            anomaly_score = -iforest.score_samples(x_d)[0]  # higher = more anomalous
            drift_score = min(100, max(0, anomaly_score * 50 + 30))

            x_c = scaler_combined.transform(np.hstack([
                np.array([[drift_features_list[i][name] for name in DRIFT_FEATURES]]),
                x_p
            ]))
            cluster = kmeans.predict(x_c)[0]
            peer_label = label_map[cluster]

            logger.info(f"  {user.name}: placement={pred_placement:.1f}% drift={drift_score:.1f} cluster={peer_label}")

    finally:
        db.close()


if __name__ == "__main__":
    train()
