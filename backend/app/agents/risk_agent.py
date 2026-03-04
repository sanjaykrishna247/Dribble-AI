"""Dribble AI - Agent 4: Risk Management Agent.

Identifies risks in career preparation path before they become critical.
Uses rule-based analysis across 4 risk categories.
"""

import logging
from datetime import date, timedelta
from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import Activity, DriftScore, Risk, WellnessLog, User, ChatHistory

logger = logging.getLogger(__name__)


class RiskManagementAgent:
    """Agent 4: Risk identification and mitigation recommendations."""

    # FAANG expectations
    FAANG_TARGETS = {
        "min_dsa_problems": 150,
        "min_dsa_monthly": 50,
        "min_system_design": True,
        "min_aptitude_score": 75,
    }

    GENERAL_TARGETS = {
        "min_dsa_problems": 80,
        "min_dsa_monthly": 25,
        "min_aptitude_score": 60,
    }

    def __init__(self, db: Session):
        self.db = db

    def scan_risks(self, user_id: int) -> List[Risk]:
        """Perform a comprehensive risk scan for a student."""
        logger.info(f"Scanning risks for user {user_id}")

        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return []

        risks = []

        # Check all 4 risk categories
        goal_risk = self._check_goal_misalignment(user)
        if goal_risk:
            risks.append(goal_risk)

        timeline_risk = self._check_timeline_risk(user)
        if timeline_risk:
            risks.append(timeline_risk)

        skill_gap_risk = self._check_skill_gap_risk(user)
        if skill_gap_risk:
            risks.append(skill_gap_risk)

        wellness_risk = self._check_wellness_risk(user)
        if wellness_risk:
            risks.append(wellness_risk)

        comm_risk = self._check_communication_risk(user)
        if comm_risk:
            risks.append(comm_risk)

        # Save all new risks
        for risk in risks:
            # Check if similar active risk already exists
            existing = self.db.query(Risk).filter(
                Risk.user_id == user_id,
                Risk.risk_type == risk.risk_type,
                Risk.resolved == False,
            ).first()
            if not existing:
                self.db.add(risk)

        self.db.commit()

        # Return all unresolved risks
        return self.db.query(Risk).filter(
            Risk.user_id == user_id,
            Risk.resolved == False,
        ).all()

    def _check_goal_misalignment(self, user: User) -> Risk:
        """Risk Category 1: Check if actions match declared goals."""
        companies = [c.lower() for c in (user.target_companies or [])]
        is_faang = any(c in ["google", "meta", "amazon", "apple", "microsoft", "netflix", "faang"]
                       for c in companies)

        targets = self.FAANG_TARGETS if is_faang else self.GENERAL_TARGETS

        # Count DSA problems in last 30 days
        cutoff_30 = date.today() - timedelta(days=30)
        coding_30d = self.db.query(Activity).filter(
            Activity.user_id == user.id,
            Activity.activity_type == "coding",
            Activity.date >= cutoff_30,
        ).count()

        # Total coding problems
        total_coding = self.db.query(Activity).filter(
            Activity.user_id == user.id,
            Activity.activity_type == "coding",
        ).count()

        target_label = "FAANG" if is_faang else "product-based"
        monthly_target = targets["min_dsa_monthly"]

        if coding_30d < monthly_target * 0.4:  # Less than 40% of target
            severity = "high" if is_faang else "medium"
            return Risk(
                user_id=user.id,
                risk_type="goal_misalignment",
                severity=severity,
                description=f"Target: {target_label} companies, but only {coding_30d} DSA problems solved in last 30 days (expected: {monthly_target}+). Total solved: {total_coding}.",
                mitigation=f"Solve 5 DSA problems daily for next 4 weeks. Focus on medium difficulty. Use LeetCode patterns guide. Target {monthly_target}+ problems per month.",
                timeline_to_resolve="4 weeks",
                resolution_tasks=[
                    {"task": f"Solve {monthly_target} problems this month", "completed": False},
                    {"task": "Identify 3 weak DSA topics", "completed": False},
                    {"task": "Complete a mock coding contest", "completed": False}
                ]
            )
        elif coding_30d < monthly_target * 0.7:
            return Risk(
                user_id=user.id,
                risk_type="goal_misalignment",
                severity="low",
                description=f"Slightly behind target for {target_label} prep: {coding_30d}/{monthly_target} problems in last 30 days.",
                mitigation=f"Increase daily problem count by 1-2. Focus on weak areas.",
                timeline_to_resolve="2 weeks",
            )

        return None

    def _check_timeline_risk(self, user: User) -> Risk:
        """Risk Category 2: Check if timeline is realistic."""
        if not user.placement_timeline:
            return None

        days_left = (user.placement_timeline - date.today()).days
        if days_left < 0:
            return Risk(
                user_id=user.id,
                risk_type="timeline_risk",
                severity="critical",
                mitigation="Update placement timeline to a realistic future date. Reassess goals.",
                timeline_to_resolve="Immediately",
                resolution_tasks=[{"task": "Update target placement date in settings", "completed": False}]
            )

        # Get current drift status
        latest_drift = self.db.query(DriftScore).filter(
            DriftScore.user_id == user.id,
        ).order_by(desc(DriftScore.date)).first()

        drift_status = latest_drift.status if latest_drift else "yellow"
        drift_score = latest_drift.drift_score if latest_drift else 50

        if days_left < 90 and drift_status == "red":
            return Risk(
                user_id=user.id,
                risk_type="timeline_risk",
                severity="critical",
                description=f"Only {days_left} days until placement with RED drift status ({drift_score:.0f}%). Immediate action required.",
                mitigation="Intensive daily preparation needed: 4-5 hours minimum. Consider extending timeline if possible. Focus on high-impact areas only.",
                timeline_to_resolve="Immediately",
                resolution_tasks=[
                    {"task": "Create emergency 30-day schedule", "completed": False},
                    {"task": "Complete 3 full-length mock interviews", "completed": False},
                    {"task": "Review top 50 FAANG questions", "completed": False}
                ]
            )
        elif days_left < 120 and drift_status == "yellow":
            return Risk(
                user_id=user.id,
                risk_type="timeline_risk",
                severity="high",
                description=f"{days_left} days until placement with YELLOW drift status ({drift_score:.0f}%). Need to accelerate preparation.",
                mitigation="Increase daily study time. Prioritize coding and aptitude. Attend at least 2 mock interviews per week.",
                timeline_to_resolve="4 weeks",
                resolution_tasks=[
                    {"task": "Schedule 2 mock interviews this week", "completed": False},
                    {"task": "Solve 5 high-impact DSA problems", "completed": False}
                ]
            )
        elif days_left < 60:
            return Risk(
                user_id=user.id,
                risk_type="timeline_risk",
                severity="medium",
                description=f"Only {days_left} days until placement. Time is limited.",
                mitigation="Focus on interview-ready skills: DSA, system design basics, communication. Do daily mock interviews.",
                timeline_to_resolve="2 weeks",
                resolution_tasks=[{"task": "Practice 3 common interview questions in front of mirror", "completed": False}]
            )

        return None

    def _check_skill_gap_risk(self, user: User) -> Risk:
        """Risk Category 3: Identify completely missing critical skills."""
        cutoff = date.today() - timedelta(days=90)
        activities = self.db.query(Activity).filter(
            Activity.user_id == user.id,
            Activity.date >= cutoff,
        ).all()

        missing_skills = []

        # Check for system design
        has_system_design = any(
            isinstance(a.value, dict) and "system design" in str(a.value).lower()
            for a in activities
        )
        if not has_system_design:
            role = (user.target_role or "").lower()
            if "engineer" in role or "developer" in role:
                missing_skills.append("System Design")

        # Check for projects
        has_projects = any(
            isinstance(a.value, dict) and a.value.get("activity") == "project"
            for a in activities
        )
        if not has_projects:
            missing_skills.append("Project Portfolio")

        # Check for soft skills
        soft_count = sum(1 for a in activities if a.activity_type == "soft_skill")
        if soft_count == 0:
            missing_skills.append("Communication & Soft Skills")

        if len(missing_skills) >= 2:
            return Risk(
                user_id=user.id,
                risk_type="skill_gap_risk",
                severity="high",
                description=f"Missing critical skills: {', '.join(missing_skills)}. These are essential for {user.target_role or 'your target role'}.",
                mitigation=f"Start with: {missing_skills[0]}. Dedicate 2-3 hours per week to each missing area. Build at least 1 project to showcase.",
                timeline_to_resolve="6 weeks",
                resolution_tasks=[{"task": f"Watch intro course for {s}", "completed": False} for s in missing_skills] + [
                    {"task": "Build 1 MVP project", "completed": False}
                ]
            )
        elif missing_skills:
            return Risk(
                user_id=user.id,
                risk_type="skill_gap_risk",
                severity="medium",
                description=f"Missing skill: {missing_skills[0]}. Important for your target role.",
                mitigation=f"Start with: {missing_skills[0]}. Build a small project or complete a certification.",
                timeline_to_resolve="4 weeks",
                resolution_tasks=[{"task": f"Complete project/module for {missing_skills[0]}", "completed": False}]
            )

        return None

    def _check_wellness_risk(self, user: User) -> Risk:
        """Risk Category 4: Detect burnout patterns."""
        cutoff = date.today() - timedelta(days=14)
        activities = self.db.query(Activity).filter(
            Activity.user_id == user.id,
            Activity.date >= cutoff,
        ).all()

        # Check for overwork pattern
        from collections import Counter
        daily_counts = Counter(a.date for a in activities)

        if daily_counts:
            # Check for very high activity days
            high_activity_days = sum(1 for count in daily_counts.values() if count > 8)
            consecutive_high = 0
            max_consecutive = 0
            for i in range(14):
                d = date.today() - timedelta(days=i)
                if daily_counts.get(d, 0) > 6:
                    consecutive_high += 1
                    max_consecutive = max(max_consecutive, consecutive_high)
                else:
                    consecutive_high = 0

            if max_consecutive >= 7 or high_activity_days >= 10:
                return Risk(
                    user_id=user.id,
                    risk_type="wellness_risk",
                    severity="high",
                    description=f"Burnout pattern detected: {high_activity_days} days with 8+ activities in last 2 weeks, {max_consecutive} consecutive high-intensity days.",
                    mitigation="Schedule rest days (at least 1 per week). Reduce daily targets by 30%. Take breaks every 90 minutes. Consider physical exercise.",
                    timeline_to_resolve="1 week",
                    resolution_tasks=[
                        {"task": "Take 1 full day off", "completed": False},
                        {"task": "Limit prep to 4 hours/day for 3 days", "completed": False},
                        {"task": "Go for a 30-min walk", "completed": False}
                    ]
                )

        # Check for sudden disengagement
        week1 = sum(1 for a in activities if a.date >= date.today() - timedelta(days=7))
        week2 = sum(1 for a in activities if a.date < date.today() - timedelta(days=7))

        if week2 > 0 and week1 / max(week2, 1) < 0.4:
            return Risk(
                user_id=user.id,
                risk_type="wellness_risk",
                severity="medium",
                description="Sudden activity drop detected: 60%+ decrease in last week compared to previous week. This may indicate burnout or disengagement.",
                mitigation="Set small, achievable daily goals. Start with 30 minutes of light practice. Reach out to peers or mentors if feeling overwhelmed.",
                timeline_to_resolve="1 week",
                resolution_tasks=[
                    {"task": "Solve 1 easy problem daily", "completed": False},
                    {"task": "Chat with a mentor or senior", "completed": False}
                ]
            )

        # NEW: Check for sentiment-based wellness risk (frustration detection)
        recent_chat = self.db.query(ChatHistory).filter(
            ChatHistory.user_id == user.id
        ).order_by(desc(ChatHistory.created_at)).limit(5).all()
        
        frustrated_count = sum(1 for c in recent_chat if c.sentiment == "frustrated")
        if frustrated_count >= 2:
            return Risk(
                user_id=user.id,
                risk_type="wellness_risk",
                severity="medium",
                description="User frustration detected in recent conversations. High risk of demotivation or burnout.",
                mitigation="Take a short break. Your mental health is key to placement success. Try a different topic or ask the AI for a simpler explanation.",
                timeline_to_resolve="3 days",
                resolution_tasks=[
                    {"task": "Take a 2-hour digital detox", "completed": False},
                    {"task": "Practice a mastered skill to regain confidence", "completed": False}
                ]
            )

        return None

    def _check_communication_risk(self, user: User) -> Risk:
        """Risk Category 5: Detect interview anxiety or fluency issues."""
        recent_interviews = self.db.query(ChatHistory).filter(
            ChatHistory.user_id == user.id,
            ChatHistory.session_mode == "mock_interview",
            ChatHistory.session_metadata != None
        ).order_by(desc(ChatHistory.created_at)).limit(3).all()

        if not recent_interviews:
            return None

        avg_fluency = 0
        avg_fillers = 0
        count = 0

        for interview in recent_interviews:
            meta = interview.session_metadata or {}
            metrics = meta.get("speech_metrics", {})
            if metrics:
                avg_fluency += metrics.get("fluency_score", 100)
                avg_fillers += metrics.get("filler_count", 0)
                count += 1

        if count > 0:
            avg_fluency /= count
            avg_fillers /= count

            if avg_fluency < 65 or avg_fillers > 5:
                severity = "high" if avg_fluency < 50 else "medium"
                return Risk(
                    user_id=user.id,
                    risk_type="communication_risk",
                    severity=severity,
                    description=f"Communication risk detected: Average fluency {avg_fluency:.0f}% with {avg_fillers:.1f} filler words per answer. This suggests interview anxiety or lack of clarity.",
                    mitigation="Practice 'The PAUSE Technique'. Slow down your speaking rate. Record yourself mirror-practicing for 10 mins daily.",
                    timeline_to_resolve="2 weeks",
                    resolution_tasks=[
                        {"task": "Complete 3 mock interviews without voice mode (scripted)", "completed": False},
                        {"task": "Record a 2-minute 'Tell me about yourself' pitch", "completed": False},
                        {"task": "Review common 'um/uh' fillers in your last session", "completed": False}
                    ]
                )

    def generate_intervention_calendar(self, user_id: int) -> str:
        """Generate an .ics calendar for high-risk interventions."""
        from icalendar import Calendar, Event
        from datetime import datetime, time, timedelta

        risks = self.db.query(Risk).filter(
            Risk.user_id == user_id,
            Risk.resolved == False,
            Risk.severity.in_(["high", "critical"])
        ).all()

        if not risks:
            return ""

        cal = Calendar()
        cal.add('prodid', '-//Dribble AI//Placement Intervention//EN')
        cal.add('version', '2.0')

        # Schedule 'Deep Work' slots for next 7 days
        for i in range(1, 8):
            d = date.today() + timedelta(days=i)
            # 2 hour slot from 6 PM to 8 PM
            event = Event()
            event.add('summary', f'🛡️ Dribble AI: {risks[0].risk_type} Recovery')
            event.add('description', f'Mitigation: {risks[0].mitigation}')
            event.add('dtstart', datetime.combine(d, time(18, 0, 0)))
            event.add('dtend', datetime.combine(d, time(20, 0, 0)))
            cal.add_component(event)

            if len(risks) > 1:
                # Extra slot for multiple risks
                event2 = Event()
                event2.add('summary', f'🛡️ Dribble AI: {risks[1].risk_type} Focus')
                event2.add('dtstart', datetime.combine(d, time(21, 0, 0)))
                event2.add('dtend', datetime.combine(d, time(22, 0, 0)))
                cal.add_component(event2)

        return cal.to_ical().decode("utf-8")

    def get_risk_summary(self, user_id: int) -> dict:
        """Get overall risk summary for a student (with ML peer clustering)."""
        risks = self.db.query(Risk).filter(
            Risk.user_id == user_id,
            Risk.resolved == False,
        ).all()

        severity_scores = {"low": 20, "medium": 40, "high": 70, "critical": 95}
        if not risks:
            result = {"overall_risk": "Low", "risk_score": 0, "risks": []}
        else:
            max_severity = max(severity_scores.get(r.severity, 0) for r in risks)
            risk_score = min(max_severity + len(risks) * 5, 100)

            # ─── Integration: Drift-Aware Risk ───────────
            try:
                from app.agents.drift_agent import DriftDetectionAgent
                drift_agent = DriftDetectionAgent(self.db)
                drift_analysis = drift_agent.get_drift_analysis(user_id)
                drift_val = drift_analysis.get("drift_score", 0)
                
                # Add up to 20 points to risk score based on high drift (> 50)
                if drift_val > 50:
                    bonus = min(20, (drift_val - 50) * 0.4)
                    risk_score = min(100, risk_score + bonus)
                    logger.info(f"  [Risk] Drift bonus for user {user_id}: +{bonus:.1f}")
            except Exception as e:
                logger.warning(f"  [Risk] Could not integrate drift: {e}")

            if risk_score >= 80:
                overall = "Critical"
            elif risk_score >= 60:
                overall = "High"
            elif risk_score >= 30:
                overall = "Medium"
            else:
                overall = "Low"

            result = {
                "overall_risk": overall,
                "risk_score": risk_score,
                "risk_count": len(risks),
            }

        # ─── ML: K-Means Peer Clustering ─────────────
        try:
            import numpy as np
            from ml.model_loader import load_model
            bundle = load_model("kmeans_peers.pkl")
            if bundle:
                model = bundle["model"]
                scaler = bundle["scaler"]
                drift_feats = bundle["drift_features"]
                placement_feats = bundle["placement_features"]
                label_map = bundle["label_map"]

                from ml.train_models import extract_drift_features, extract_placement_features
                user = self.db.query(User).filter(User.id == user_id).first()
                if user:
                    df = extract_drift_features(self.db, user)
                    pf = extract_placement_features(self.db, user)
                    x_drift = np.array([[df.get(f, 0) for f in drift_feats]])
                    x_place = np.array([[pf.get(f, 0) for f in placement_feats]])
                    x_combined = np.hstack([x_drift, x_place])
                    x_scaled = scaler.transform(x_combined)
                    cluster = model.predict(x_scaled)[0]
                    peer_label = label_map.get(int(cluster), "unknown")

                    result["peer_cluster"] = peer_label
                    result["ml_powered"] = True
                    logger.info(f"  [ML] K-Means cluster for user {user_id}: {peer_label}")
        except Exception as e:
            logger.warning(f"  [ML] K-Means clustering failed: {e}")
            result["ml_powered"] = False

        return result

    def get_peer_benchmark(self, user_id: int) -> dict:
        """Compare user risk scores against the top 10% successful candidates."""
        user_summary = self.get_risk_summary(user_id)
        
        # Mocking benchmark data based on real 'successful' profiles (top 10% of users)
        # In a real system, this would be an aggregate query over users with placement_status='offered'
        benchmark = {
            "avg_risk_score": 15,
            "avg_critical_risks": 0.2,
            "avg_wellness_stability": 85,
            "comparison": {
                "risk_gap": round(user_summary["risk_score"] - 15, 1),
                "status": "Competitive" if user_summary["risk_score"] < 25 else "Trailing"
            }
        }
        return benchmark

    def get_company_readiness(self, user_id: int, company: str = "Google") -> dict:
        """Map user risks against specific company hiring standards."""
        # Weighted standards for different tiers
        standards = {
            "Google": {"dsa": 90, "system_design": 85, "communication": 80, "consistency": 95},
            "Amazon": {"leadership_principles": 90, "dsa": 80, "system_design": 75, "consistency": 85},
            "Startups": {"problem_solving": 90, "speed": 95, "fullstack": 80}
        }
        
        target = standards.get(company, standards["Google"])
        user_risks = self.db.query(Risk).filter(Risk.user_id == user_id, Risk.resolved == False).all()
        risk_types = [r.risk_type for r in user_risks]
        
        # Calculate scores (100 - risk_penalties)
        scores = {
            "dsa": 90 if "goal_misalignment" not in risk_types else 65,
            "system_design": 85 if "skill_gap_risk" not in risk_types else 40,
            "communication": 80 if "communication_risk" not in risk_types else 50,
            "consistency": 95 if "timeline_risk" not in risk_types else 60
        }
        
        return {
            "company": company,
            "radar_data": [
                {"subject": "DSA", "user": scores["dsa"], "target": target["dsa"]},
                {"subject": "System Design", "user": scores["system_design"], "target": target["system_design"]},
                {"subject": "Communication", "user": scores["communication"], "target": target["communication"]},
                {"subject": "Consistency", "user": scores["consistency"], "target": target["consistency"]}
            ],
            "readiness_score": sum(scores.values()) / 4
        }
