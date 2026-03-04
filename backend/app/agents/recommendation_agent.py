"""Dribble AI - Agent 3: Recommendation Agent.

Generates personalized weekly improvement plans using
rule-based analysis and skill gap identification.
"""

import logging
from datetime import date, timedelta
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import Activity, DriftScore, Recommendation, Risk, User

logger = logging.getLogger(__name__)


class RecommendationAgent:
    """Agent 3: Personalized recommendation generation."""

    # Resource database
    RESOURCES = {
        "Dynamic Programming": [
            {"name": "LeetCode DP Patterns", "url": "https://leetcode.com/tag/dynamic-programming/", "type": "practice"},
            {"name": "Neetcode DP Playlist", "url": "https://neetcode.io/roadmap", "type": "video"},
        ],
        "System Design": [
            {"name": "System Design Primer", "url": "https://github.com/donnemartin/system-design-primer", "type": "reading"},
            {"name": "Gaurav Sen YouTube", "url": "https://youtube.com/c/GauravSensei", "type": "video"},
        ],
        "Data Structures": [
            {"name": "LeetCode DS Problems", "url": "https://leetcode.com/tag/data-structure/", "type": "practice"},
            {"name": "Abdul Bari Algorithms", "url": "https://youtube.com/c/AbdulBari", "type": "video"},
        ],
        "Communication Skills": [
            {"name": "Toastmasters Guide", "url": "https://www.toastmasters.org/", "type": "practice"},
            {"name": "TED Talk Analysis", "url": "https://www.ted.com/", "type": "video"},
        ],
        "Aptitude": [
            {"name": "IndiaBix Aptitude", "url": "https://www.indiabix.com/", "type": "practice"},
            {"name": "RS Aggarwal Practice", "url": "#", "type": "book"},
        ],
        "Graph Algorithms": [
            {"name": "LeetCode Graph Problems", "url": "https://leetcode.com/tag/graph/", "type": "practice"},
            {"name": "William Fiset Graph Theory", "url": "https://youtube.com/c/WilliamFiset-videos", "type": "video"},
        ],
        "Trees & Binary Trees": [
            {"name": "LeetCode Tree Problems", "url": "https://leetcode.com/tag/tree/", "type": "practice"},
        ],
        "SQL & Databases": [
            {"name": "SQLBolt Interactive", "url": "https://sqlbolt.com/", "type": "practice"},
            {"name": "Mode SQL Tutorial", "url": "https://mode.com/sql-tutorial/", "type": "tutorial"},
        ],
        "Mock Interviews": [
            {"name": "Pramp Free Mock Interviews", "url": "https://www.pramp.com/", "type": "practice"},
            {"name": "InterviewBit", "url": "https://www.interviewbit.com/", "type": "practice"},
        ],
    }

    DAILY_PLAN_TEMPLATE = [
        {"day": "Monday", "focus": "coding", "description": "Solve {n} coding problems ({difficulty} difficulty)"},
        {"day": "Tuesday", "focus": "coding+theory", "description": "Study {topic1} theory + solve 2 problems"},
        {"day": "Wednesday", "focus": "aptitude", "description": "Complete aptitude mock test + review mistakes"},
        {"day": "Thursday", "focus": "coding", "description": "Solve {n} coding problems, focus on {topic2}"},
        {"day": "Friday", "focus": "soft_skills", "description": "Practice communication: {soft_activity}"},
        {"day": "Saturday", "focus": "project+coding", "description": "Work on project/portfolio + solve problems"},
        {"day": "Sunday", "focus": "review", "description": "Weekly review + plan next week + light practice"},
    ]

    def __init__(self, db: Session):
        self.db = db

    def generate_recommendations(self, user_id: int) -> Optional[Recommendation]:
        """Generate a personalized weekly plan for a student."""
        logger.info(f"Generating recommendations for user {user_id}")

        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None

        # Analyze current state
        gaps = self._identify_skill_gaps(user)
        priority_topics = self._prioritize_topics(gaps, user)
        daily_goals = self._create_daily_plan(priority_topics, gaps)
        weekly_target = self._set_weekly_target(gaps, user)

        # Build plan
        plan = {
            "priority_topics": priority_topics[:5],
            "daily_goals": daily_goals,
            "weekly_target": weekly_target,
            "resources": self._match_resources(priority_topics[:5]),
            "rationale": self._generate_rationale(gaps, user),
        }

        # Calculate the Monday of the current week
        today = date.today()
        monday = today - timedelta(days=today.weekday())

        rec = Recommendation(
            user_id=user_id,
            week_start_date=monday,
            plan=plan,
            status="active",
            completion_percentage=0.0,
        )
        self.db.add(rec)
        self.db.commit()
        self.db.refresh(rec)

        logger.info(f"Recommendations generated for user {user_id}: {priority_topics[:3]}")
        return rec

    def _identify_skill_gaps(self, user: User) -> dict:
        """Identify skill gaps based on activity analysis."""
        user_id = user.id
        cutoff = date.today() - timedelta(days=30)

        activities = self.db.query(Activity).filter(
            Activity.user_id == user_id,
            Activity.date >= cutoff,
        ).all()

        coding = [a for a in activities if a.activity_type == "coding"]
        aptitude = [a for a in activities if a.activity_type == "aptitude"]
        soft = [a for a in activities if a.activity_type == "soft_skill"]
        industry = [a for a in activities if a.activity_type == "industry_exposure"]

        # Count by difficulty
        easy = sum(1 for a in coding if isinstance(a.value, dict) and a.value.get("difficulty") == "easy")
        medium = sum(1 for a in coding if isinstance(a.value, dict) and a.value.get("difficulty") == "medium")
        hard = sum(1 for a in coding if isinstance(a.value, dict) and a.value.get("difficulty") == "hard")

        # Aptitude scores
        apt_scores = [a.value.get("score", 0) / a.value.get("max_score", 100) * 100
                      for a in aptitude if isinstance(a.value, dict) and "score" in a.value]

        return {
            "total_coding_30d": len(coding),
            "easy": easy,
            "medium": medium,
            "hard": hard,
            "aptitude_avg": sum(apt_scores) / max(len(apt_scores), 1),
            "aptitude_count": len(aptitude),
            "soft_skills_count": len(soft),
            "industry_exposure_count": len(industry),
            "needs_more_coding": len(coding) < 30,
            "needs_harder_problems": medium + hard < len(coding) * 0.5 if coding else True,
            "needs_aptitude": len(aptitude) < 4,
            "needs_soft_skills": len(soft) < 2,
            "needs_industry": len(industry) < 2,
        }

    def _prioritize_topics(self, gaps: dict, user: User) -> list:
        """Select priority topics based on gaps and target role."""
        topics = []

        # Always include coding topics
        if gaps["needs_more_coding"] or gaps["needs_harder_problems"]:
            topics.append("Dynamic Programming")
            topics.append("Data Structures")

        if gaps["needs_harder_problems"]:
            topics.append("Graph Algorithms")

        if gaps["needs_aptitude"]:
            topics.append("Aptitude")

        if gaps["needs_soft_skills"]:
            topics.append("Communication Skills")

        # Role-specific additions
        role = (user.target_role or "").lower()
        if "engineer" in role or "developer" in role:
            if "System Design" not in topics:
                topics.append("System Design")
        if "data" in role:
            if "SQL & Databases" not in topics:
                topics.append("SQL & Databases")

        # Always suggest mock interviews if placement is near
        if user.placement_timeline:
            days_left = (user.placement_timeline - date.today()).days
            if days_left < 120:
                topics.append("Mock Interviews")

        return topics[:5] if topics else ["Data Structures", "Aptitude", "Communication Skills"]

    def _create_daily_plan(self, priority_topics: list, gaps: dict) -> list:
        """Create a day-by-day plan for the week."""
        n_problems = 3 if gaps.get("needs_more_coding") else 2
        difficulty = "medium" if gaps.get("needs_harder_problems") else "easy-medium"
        topic1 = priority_topics[0] if priority_topics else "Data Structures"
        topic2 = priority_topics[1] if len(priority_topics) > 1 else "Dynamic Programming"

        soft_activities = ["Mock presentation (5 mins)", "Group discussion practice",
                          "Record yourself explaining a concept", "Write a blog post"]

        daily_goals = []
        for i, template in enumerate(self.DAILY_PLAN_TEMPLATE):
            task = template["description"].format(
                n=n_problems,
                difficulty=difficulty,
                topic1=topic1,
                topic2=topic2,
                soft_activity=soft_activities[i % len(soft_activities)],
            )
            resources = self.RESOURCES.get(topic1 if template["focus"] == "coding" else topic2, [])
            daily_goals.append({
                "day": template["day"],
                "task": task,
                "focus": template["focus"],
                "resources": [r["name"] for r in resources[:2]],
            })

        return daily_goals

    def _set_weekly_target(self, gaps: dict, user: User) -> str:
        """Set an achievable weekly target."""
        problem_target = 15 if gaps["needs_more_coding"] else 10
        parts = [f"Complete {problem_target} coding problems"]

        if gaps["needs_aptitude"]:
            parts.append("2 aptitude mock tests")
        if gaps["needs_soft_skills"]:
            parts.append("1 mock interview or presentation")

        return ", ".join(parts)

    def _match_resources(self, topics: list) -> dict:
        """Match topics with learning resources."""
        result = {}
        for topic in topics:
            result[topic] = self.RESOURCES.get(topic, [{"name": f"Search for {topic} resources", "type": "self-study"}])
        return result

    def _generate_rationale(self, gaps: dict, user: User) -> list:
        """Generate brief explanations for why each recommendation is made."""
        reasons = []
        if gaps["needs_more_coding"]:
            reasons.append(f"Only {gaps['total_coding_30d']} problems solved in last 30 days (target: 30+)")
        if gaps["needs_harder_problems"]:
            reasons.append(f"Need more medium/hard problems: {gaps['medium']}M + {gaps['hard']}H vs {gaps['easy']}E")
        if gaps["needs_aptitude"]:
            reasons.append(f"Only {gaps['aptitude_count']} aptitude tests in 30 days (target: 4+)")
        if gaps["needs_soft_skills"]:
            reasons.append(f"Only {gaps['soft_skills_count']} soft skill activities (target: 2+/month)")
        return reasons
