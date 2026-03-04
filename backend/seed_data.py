"""Dribble AI - Seed Data Generation Script.

Creates 5 synthetic students with 90 days of activity data.
Run: python seed_data.py
"""

import random
import sys
import os
from datetime import date, timedelta, datetime

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal, Base
from app.models import (
    User, Activity, DriftScore, PlacementProbability,
    Recommendation, Risk, WellnessLog,
)
from app.auth import hash_password

random.seed(42)


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created")


def seed_users(db):
    """Create 5 sample students."""
    users_data = [
        {
            "name": "Rajesh Kumar",
            "email": "rajesh@dribble.ai",
            "password": "password123",
            "target_role": "Software Engineer",
            "target_companies": ["Microsoft", "Google", "Amazon"],
            "placement_timeline": date.today() + timedelta(days=180),
            "github_username": "rajesh-k-dev",
            "leetcode_username": "rajesh_codes",
            "hackerrank_username": "rajesh_kumar",
        },
        {
            "name": "Priya Sharma",
            "email": "priya@dribble.ai",
            "password": "password123",
            "target_role": "Data Scientist",
            "target_companies": ["Google", "Meta", "Netflix"],
            "placement_timeline": date.today() + timedelta(days=120),
            "github_username": "priya-ml",
            "leetcode_username": "priya_ds",
            "hackerrank_username": "priya_sharma",
        },
        {
            "name": "Arjun Patel",
            "email": "arjun@dribble.ai",
            "password": "password123",
            "target_role": "Software Engineer",
            "target_companies": ["Google", "Amazon", "Apple", "Meta"],
            "placement_timeline": date.today() + timedelta(days=150),
            "github_username": "arjun-patel",
            "leetcode_username": "arjun_swe",
            "hackerrank_username": "arjun_p",
        },
        {
            "name": "Ananya Reddy",
            "email": "ananya@dribble.ai",
            "password": "password123",
            "target_role": "Software Engineer",
            "target_companies": ["Flipkart", "Razorpay", "Swiggy"],
            "placement_timeline": date.today() + timedelta(days=200),
            "github_username": "ananya-dev",
            "leetcode_username": "ananya_r",
            "hackerrank_username": "ananya_reddy",
        },
        {
            "name": "Vikram Singh",
            "email": "vikram@dribble.ai",
            "password": "password123",
            "target_role": "Core Engineer",
            "target_companies": ["Qualcomm", "Intel", "Samsung"],
            "placement_timeline": date.today() + timedelta(days=160),
            "github_username": "vikram-sys",
            "leetcode_username": "vikram_core",
            "hackerrank_username": "vikram_singh",
        },
    ]

    users = []
    for data in users_data:
        existing = db.query(User).filter(User.email == data["email"]).first()
        if existing:
            # Update passwords and platform usernames on existing users
            existing.password_hash = hash_password(data["password"])
            existing.github_username = data.get("github_username")
            existing.leetcode_username = data.get("leetcode_username")
            existing.hackerrank_username = data.get("hackerrank_username")
            users.append(existing)
            continue
        user = User(
            name=data["name"],
            email=data["email"],
            password_hash=hash_password(data["password"]),
            target_role=data["target_role"],
            target_companies=data["target_companies"],
            placement_timeline=data["placement_timeline"],
            github_username=data.get("github_username"),
            leetcode_username=data.get("leetcode_username"),
            hackerrank_username=data.get("hackerrank_username"),
        )
        db.add(user)
        users.append(user)

    db.commit()
    for u in users:
        db.refresh(u)
    print(f"✅ {len(users)} users created/loaded")
    return users


PLATFORMS = ["leetcode", "codeforces", "hackerrank", "gfg"]
DIFFICULTIES = ["easy", "medium", "hard"]
TOPICS = ["arrays", "strings", "dp", "graphs", "trees", "sorting",
          "binary_search", "linked_list", "stack", "hash_map"]


def gen_coding(d, profile):
    """Generate coding activities for a day."""
    count = max(0, int(random.gauss(profile["daily_problems"], profile["variance"])))
    acts = []
    for _ in range(count):
        diff_weights = profile.get("diff_weights", [0.3, 0.5, 0.2])
        diff = random.choices(DIFFICULTIES, weights=diff_weights, k=1)[0]
        acts.append({
            "activity_type": "coding",
            "date": d,
            "value": {
                "platform": random.choice(PLATFORMS),
                "difficulty": diff,
                "topic": random.choice(TOPICS),
                "solved": random.random() < 0.85,
            },
            "source": "api",
        })
    return acts


def gen_aptitude(d, profile):
    """Generate aptitude activities."""
    if random.random() < profile.get("apt_freq", 0.15):
        score = max(20, min(100, int(random.gauss(profile["apt_mean"], 10))))
        return [{
            "activity_type": "aptitude",
            "date": d,
            "value": {
                "test_name": f"Quant Mock Test",
                "score": score,
                "max_score": 100,
            },
            "source": "api",
        }]
    return []


def gen_soft_skill(d, profile):
    """Generate soft skill activities."""
    if random.random() < profile.get("soft_freq", 0.07):
        activities_list = ["presentation", "discussion", "debate", "interview"]
        return [{
            "activity_type": "soft_skill",
            "date": d,
            "value": {
                "activity": random.choice(activities_list),
                "topic": "Career Skills",
                "duration_minutes": random.choice([30, 45, 60]),
            },
            "source": "api",
        }]
    return []


def gen_industry(d, profile):
    """Generate industry exposure activities."""
    if random.random() < profile.get("ind_freq", 0.05):
        act_type = random.choice(["workshop", "seminar", "project", "hackathon"])
        return [{
            "activity_type": "industry_exposure",
            "date": d,
            "value": {"activity": act_type, "description": f"{act_type} participation"},
            "source": "api",
        }]
    return []


STUDENT_PROFILES = {
    # Student A: Rajesh - Consistent Performer (GREEN)
    0: {
        "daily_problems": 4, "variance": 1.5, "diff_weights": [0.2, 0.5, 0.3],
        "apt_freq": 0.2, "apt_mean": 82, "soft_freq": 0.1, "ind_freq": 0.08,
        "drift_target": 18, "prob_target": 78,
    },
    # Student B: Priya - Slight Drift (YELLOW, declining)
    1: {
        "daily_problems": 3, "variance": 2.0, "diff_weights": [0.3, 0.5, 0.2],
        "apt_freq": 0.12, "apt_mean": 70, "soft_freq": 0.06, "ind_freq": 0.04,
        "drift_target": 38, "prob_target": 54, "decline_after_day": 60,
    },
    # Student C: Arjun - Critical State (RED)
    2: {
        "daily_problems": 1, "variance": 1.5, "diff_weights": [0.6, 0.3, 0.1],
        "apt_freq": 0.05, "apt_mean": 55, "soft_freq": 0.02, "ind_freq": 0.02,
        "drift_target": 67, "prob_target": 23, "skip_prob": 0.4,
    },
    # Student D: Ananya - Improving Trend (YELLOW → GREEN)
    3: {
        "daily_problems": 2, "variance": 1.5, "diff_weights": [0.3, 0.5, 0.2],
        "apt_freq": 0.15, "apt_mean": 75, "soft_freq": 0.08, "ind_freq": 0.06,
        "drift_target": 29, "prob_target": 61, "improve_after_day": 60,
    },
    # Student E: Vikram - Burnout Risk (YELLOW)
    4: {
        "daily_problems": 7, "variance": 2.0, "diff_weights": [0.15, 0.45, 0.4],
        "apt_freq": 0.25, "apt_mean": 65, "soft_freq": 0.03, "ind_freq": 0.03,
        "drift_target": 42, "prob_target": 48,
    },
}


def seed_activities(db, users):
    """Generate 90 days of activities for each student."""
    today = date.today()
    total = 0

    for idx, user in enumerate(users):
        # Check if data already exists
        existing = db.query(Activity).filter(Activity.user_id == user.id).count()
        if existing > 50:
            print(f"  ⏭️  {user.name}: already has {existing} activities, skipping")
            continue

        profile = STUDENT_PROFILES[idx]
        activities = []

        for day_offset in range(90, 0, -1):
            d = today - timedelta(days=day_offset)
            p = dict(profile)  # copy

            # Priya: decline after day 60
            if idx == 1 and day_offset < 30:
                p["daily_problems"] = 1
                p["apt_freq"] = 0.05

            # Arjun: random skips
            if idx == 2 and random.random() < profile.get("skip_prob", 0):
                continue

            # Ananya: improvement after day 60
            if idx == 3 and day_offset < 30:
                p["daily_problems"] = 4
                p["apt_freq"] = 0.2
                p["diff_weights"] = [0.2, 0.5, 0.3]

            activities.extend(gen_coding(d, p))
            activities.extend(gen_aptitude(d, p))
            activities.extend(gen_soft_skill(d, p))
            activities.extend(gen_industry(d, p))

        for act_data in activities:
            db.add(Activity(user_id=user.id, **act_data))
            total += 1

        print(f"  📊 {user.name}: {len(activities)} activities generated")

    db.commit()
    print(f"✅ Total {total} activities created")


def seed_drift_scores(db, users):
    """Generate drift score history."""
    today = date.today()
    for idx, user in enumerate(users):
        existing = db.query(DriftScore).filter(DriftScore.user_id == user.id).count()
        if existing > 10:
            continue

        target = STUDENT_PROFILES[idx]["drift_target"]
        for day_offset in range(90, 0, -1):
            d = today - timedelta(days=day_offset)
            noise = random.gauss(0, 3)

            # Apply trends
            if idx == 1:  # Priya declining
                trend_adj = (90 - day_offset) * 0.2
            elif idx == 3:  # Ananya improving
                trend_adj = -(90 - day_offset) * 0.15 if day_offset < 30 else 0
            else:
                trend_adj = 0

            score = max(0, min(100, target + noise + trend_adj))
            status = "green" if score <= 30 else ("yellow" if score <= 50 else "red")

            db.add(DriftScore(
                user_id=user.id, date=d,
                drift_score=round(score, 1), status=status,
                trend="stable", features={},
            ))
    db.commit()
    print("✅ Drift scores seeded")


def seed_placement(db, users):
    """Generate placement probability history."""
    today = date.today()
    for idx, user in enumerate(users):
        existing = db.query(PlacementProbability).filter(PlacementProbability.user_id == user.id).count()
        if existing > 0:
            continue

        target = STUDENT_PROFILES[idx]["prob_target"]
        weaknesses_map = {
            0: [],
            1: ["Coding Practice", "Consistency"],
            2: ["Coding Practice", "System Design", "Aptitude Skills"],
            3: ["Industry Exposure"],
            4: ["Soft Skills", "Work-Life Balance"],
        }

        for week in range(12, 0, -1):
            d = today - timedelta(weeks=week)
            noise = random.gauss(0, 3)
            prob = max(5, min(98, target + noise))
            
            # Simple waterfall data for seeded students
            waterfall = {
                "coding": round(prob * 0.4, 1),
                "aptitude": round(prob * 0.2, 1),
                "consistency": round(prob * 0.2, 1),
                "drift": round(prob * 0.1, 1),
                "time": round(prob * 0.1, 1)
            }
            
            db.add(PlacementProbability(
                user_id=user.id, date=d,
                probability=round(prob, 1), confidence=65.0,
                weakness_areas=weaknesses_map.get(idx, []),
                waterfall_data=waterfall
            ))
    db.commit()
    print("✅ Placement probabilities seeded")


def seed_risks(db, users):
    """Generate risk records for relevant students."""
    risks_data = [
        # Priya: timeline risk
        {
            "user_idx": 1,
            "risk_type": "timeline_risk",
            "severity": "high",
            "description": "Only 4 months until placement with declining activity. Need to accelerate preparation.",
            "mitigation": "Increase daily study time to 4+ hours. Focus on DSA and aptitude. Schedule 2 mock interviews per week.",
            "timeline_to_resolve": "4 weeks",
        },
        # Arjun: goal misalignment
        {
            "user_idx": 2,
            "risk_type": "goal_misalignment",
            "severity": "high",
            "description": "Target: FAANG companies, but only 15 DSA problems solved in last 30 days (expected: 50+). Total solved: ~40.",
            "mitigation": "Solve 5 DSA problems daily for next 4 weeks. Focus on medium difficulty. Use LeetCode patterns guide.",
            "timeline_to_resolve": "4 weeks",
        },
        # Arjun: skill gap
        {
            "user_idx": 2,
            "risk_type": "skill_gap_risk",
            "severity": "high",
            "description": "Missing critical skill: System Design. Essential for FAANG interviews.",
            "mitigation": "Start System Design Primer. Watch Gaurav Sen videos. Practice 1 design problem per week.",
            "timeline_to_resolve": "6 weeks",
        },
        # Vikram: wellness risk
        {
            "user_idx": 4,
            "risk_type": "wellness_risk",
            "severity": "high",
            "description": "Burnout pattern detected: 10+ hours daily for 10 consecutive days, declining performance despite high effort.",
            "mitigation": "Schedule rest days (at least 1 per week). Reduce daily targets by 30%. Take breaks every 90 minutes.",
            "timeline_to_resolve": "1 week",
        },
    ]

    for risk_data in risks_data:
        user = users[risk_data["user_idx"]]
        existing = db.query(Risk).filter(
            Risk.user_id == user.id,
            Risk.risk_type == risk_data["risk_type"],
        ).first()
        if existing:
            continue

        db.add(Risk(
            user_id=user.id,
            risk_type=risk_data["risk_type"],
            severity=risk_data["severity"],
            description=risk_data["description"],
            mitigation=risk_data["mitigation"],
            timeline_to_resolve=risk_data["timeline_to_resolve"],
        ))
    db.commit()
    print("✅ Risks seeded")


def seed_recommendations(db, users):
    """Generate sample recommendations."""
    today = date.today()
    monday = today - timedelta(days=today.weekday())

    for idx, user in enumerate(users):
        existing = db.query(Recommendation).filter(Recommendation.user_id == user.id).count()
        if existing > 0:
            continue

        plan = {
            "priority_topics": ["Dynamic Programming", "System Design", "Aptitude"][: 3 if idx != 0 else 2],
            "daily_goals": [
                {"day": "Monday", "task": "Solve 3 DP problems (medium)", "resources": ["LeetCode DP Patterns"]},
                {"day": "Tuesday", "task": "Study system design + 2 problems", "resources": ["System Design Primer"]},
                {"day": "Wednesday", "task": "Aptitude mock test + review", "resources": ["IndiaBix"]},
                {"day": "Thursday", "task": "Solve 3 graph problems", "resources": ["LeetCode Graph"]},
                {"day": "Friday", "task": "Mock presentation practice", "resources": ["Toastmasters"]},
                {"day": "Saturday", "task": "Project work + 2 problems", "resources": []},
                {"day": "Sunday", "task": "Weekly review + plan next week", "resources": []},
            ],
            "weekly_target": "Complete 15 coding problems, 1 mock interview, 1 aptitude test",
        }

        db.add(Recommendation(
            user_id=user.id,
            week_start_date=monday,
            plan=plan,
            status="active",
            completion_percentage=random.choice([0, 20, 40, 60]) if idx != 0 else 75,
        ))
    db.commit()
    print("✅ Recommendations seeded")


def main():
    print("🏀 Dribble AI - Seed Data Generation")
    print("=" * 50)

    create_tables()
    db = SessionLocal()

    try:
        users = seed_users(db)
        seed_activities(db, users)
        seed_drift_scores(db, users)
        seed_placement(db, users)
        seed_risks(db, users)
        seed_recommendations(db, users)

        print("\n" + "=" * 50)
        print("✅ All seed data generated successfully!")
        print("\n📋 Login Credentials:")
        print("-" * 40)
        for u in users:
            print(f"  {u.name}: {u.email} / password123")
        print("-" * 40)

    finally:
        db.close()


if __name__ == "__main__":
    main()
