"""Dribble AI - Multi-Channel Platform Connector Agent.

Fetches real preparation data from LeetCode, GitHub, and HackerRank
to power analytics, risk, and recommendation engines with live data.
"""

import logging
import httpx
from datetime import date, datetime
from typing import Dict, Any, Optional, List

from sqlalchemy.orm import Session

from app.models import User, Activity

logger = logging.getLogger(__name__)

# ─── Constants ────────────────────────────────────────────
LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql/"
GITHUB_API_URL = "https://api.github.com"
HACKERRANK_PROFILE_URL = "https://www.hackerrank.com/rest/hackers"

LEETCODE_USER_QUERY = """
query getUserProfile($username: String!) {
    matchedUser(username: $username) {
        username
        profile {
            ranking
            reputation
            starRating
        }
        submitStatsGlobal {
            acSubmissionNum {
                difficulty
                count
                submissions
            }
        }
        userCalendar {
            submissionCalendar
        }
        languageProblemCount {
            languageName
            problemsSolved
        }
    }
}
"""

LEETCODE_CONTEST_QUERY = """
query getUserContestInfo($username: String!) {
    userContestRanking(username: $username) {
        attendedContestsCount
        rating
        globalRanking
        topPercentage
    }
}
"""


class PlatformConnector:
    """Agent: Fetches and normalizes data from coding platforms."""

    def __init__(self, db: Session):
        self.db = db

    # ─── LeetCode ─────────────────────────────────────
    async def fetch_leetcode(self, username: str) -> Dict[str, Any]:
        """Fetch LeetCode stats via their public GraphQL API."""
        if not username:
            return {"error": "No LeetCode username configured"}

        logger.info(f"Fetching LeetCode data for: {username}")
        result = {
            "platform": "leetcode",
            "username": username,
            "fetched_at": datetime.utcnow().isoformat(),
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Fetch profile + submission stats
                profile_resp = await client.post(
                    LEETCODE_GRAPHQL_URL,
                    json={"query": LEETCODE_USER_QUERY, "variables": {"username": username}},
                    headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"}
                )
                profile_data = profile_resp.json().get("data", {}).get("matchedUser")

                if not profile_data:
                    return {**result, "error": f"User '{username}' not found on LeetCode"}

                # Parse submission stats
                ac_stats = profile_data.get("submitStatsGlobal", {}).get("acSubmissionNum", [])
                stats = {}
                for item in ac_stats:
                    diff = item.get("difficulty", "").lower()
                    stats[diff] = {
                        "solved": item.get("count", 0),
                        "submissions": item.get("submissions", 0),
                    }

                total_solved = sum(s["solved"] for s in stats.values())

                # Parse language stats
                lang_stats = profile_data.get("languageProblemCount", [])
                top_languages = sorted(lang_stats, key=lambda x: x.get("problemsSolved", 0), reverse=True)[:5]

                # Parse profile
                profile = profile_data.get("profile", {})

                result.update({
                    "total_solved": total_solved,
                    "easy": stats.get("easy", {}).get("solved", 0),
                    "medium": stats.get("medium", {}).get("solved", 0),
                    "hard": stats.get("hard", {}).get("solved", 0),
                    "ranking": profile.get("ranking", 0),
                    "reputation": profile.get("reputation", 0),
                    "top_languages": [{"name": l["languageName"], "count": l["problemsSolved"]} for l in top_languages],
                    "submission_calendar": profile_data.get("userCalendar", {}).get("submissionCalendar", "{}"),
                })

                # Fetch contest info
                contest_resp = await client.post(
                    LEETCODE_GRAPHQL_URL,
                    json={"query": LEETCODE_CONTEST_QUERY, "variables": {"username": username}},
                    headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"}
                )
                contest_data = contest_resp.json().get("data", {}).get("userContestRanking")
                if contest_data:
                    result["contest"] = {
                        "attended": contest_data.get("attendedContestsCount", 0),
                        "rating": round(contest_data.get("rating", 0), 1),
                        "global_ranking": contest_data.get("globalRanking", 0),
                        "top_percentage": round(contest_data.get("topPercentage", 0), 2),
                    }

        except Exception as e:
            logger.error(f"LeetCode fetch failed: {e}")
            result["error"] = str(e)

        return result

    # ─── GitHub ───────────────────────────────────────
    async def fetch_github(self, username: str) -> Dict[str, Any]:
        """Fetch GitHub stats via their public REST API v3."""
        if not username:
            return {"error": "No GitHub username configured"}

        logger.info(f"Fetching GitHub data for: {username}")
        result = {
            "platform": "github",
            "username": username,
            "fetched_at": datetime.utcnow().isoformat(),
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Fetch user profile
                user_resp = await client.get(
                    f"{GITHUB_API_URL}/users/{username}",
                    headers={"Accept": "application/vnd.github.v3+json"}
                )

                if user_resp.status_code == 404:
                    return {**result, "error": f"User '{username}' not found on GitHub"}

                if user_resp.status_code == 403:
                    return {**result, "error": "GitHub API rate limit reached (60/hr). Try again later."}

                user_data = user_resp.json()
                result.update({
                    "name": user_data.get("name", username),
                    "bio": user_data.get("bio", ""),
                    "public_repos": user_data.get("public_repos", 0),
                    "followers": user_data.get("followers", 0),
                    "following": user_data.get("following", 0),
                    "avatar_url": user_data.get("avatar_url", ""),
                    "profile_url": user_data.get("html_url", ""),
                    "created_at": user_data.get("created_at", ""),
                })

                # Fetch repos (top 10 by stars)
                repos_resp = await client.get(
                    f"{GITHUB_API_URL}/users/{username}/repos?sort=stars&per_page=10&type=owner",
                    headers={"Accept": "application/vnd.github.v3+json"}
                )
                repos = repos_resp.json() if repos_resp.status_code == 200 else []

                # Aggregate language stats
                language_counts = {}
                repo_list = []
                total_stars = 0
                for repo in repos:
                    if isinstance(repo, dict):
                        lang = repo.get("language")
                        stars = repo.get("stargazers_count", 0)
                        total_stars += stars
                        if lang:
                            language_counts[lang] = language_counts.get(lang, 0) + 1
                        repo_list.append({
                            "name": repo.get("name", ""),
                            "language": lang or "N/A",
                            "stars": stars,
                            "forks": repo.get("forks_count", 0),
                            "description": (repo.get("description") or "")[:100],
                            "url": repo.get("html_url", ""),
                            "updated_at": repo.get("updated_at", ""),
                        })

                result["total_stars"] = total_stars
                result["top_repos"] = repo_list
                result["languages"] = dict(sorted(language_counts.items(), key=lambda x: x[1], reverse=True))

                # Fetch recent events (contribution proxy)
                events_resp = await client.get(
                    f"{GITHUB_API_URL}/users/{username}/events/public?per_page=30",
                    headers={"Accept": "application/vnd.github.v3+json"}
                )
                events = events_resp.json() if events_resp.status_code == 200 else []

                push_count = sum(1 for e in events if isinstance(e, dict) and e.get("type") == "PushEvent")
                pr_count = sum(1 for e in events if isinstance(e, dict) and e.get("type") == "PullRequestEvent")

                result["recent_activity"] = {
                    "total_events_30": len(events) if isinstance(events, list) else 0,
                    "pushes": push_count,
                    "pull_requests": pr_count,
                }

        except Exception as e:
            logger.error(f"GitHub fetch failed: {e}")
            result["error"] = str(e)

        return result

    # ─── HackerRank ───────────────────────────────────
    async def fetch_hackerrank(self, username: str) -> Dict[str, Any]:
        """Fetch HackerRank stats via their semi-public REST API."""
        if not username:
            return {"error": "No HackerRank username configured"}

        logger.info(f"Fetching HackerRank data for: {username}")
        result = {
            "platform": "hackerrank",
            "username": username,
            "fetched_at": datetime.utcnow().isoformat(),
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # HackerRank has an internal REST API for profiles
                profile_resp = await client.get(
                    f"{HACKERRANK_PROFILE_URL}/{username}",
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    }
                )

                if profile_resp.status_code != 200:
                    return {**result, "error": f"User '{username}' not found on HackerRank"}

                user_data = profile_resp.json().get("model", {})

                result.update({
                    "name": user_data.get("name", username),
                    "country": user_data.get("country", ""),
                    "level": user_data.get("level", 0),
                    "followers": user_data.get("followers_count", 0),
                    "profile_url": f"https://www.hackerrank.com/{username}",
                })

                # Fetch badges
                badges_resp = await client.get(
                    f"{HACKERRANK_PROFILE_URL}/{username}/badges",
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    }
                )

                if badges_resp.status_code == 200:
                    badges_data = badges_resp.json().get("models", [])
                    result["badges"] = [
                        {
                            "name": b.get("badge_name", ""),
                            "stars": b.get("stars", 0),
                            "domain": b.get("domain", ""),
                        }
                        for b in badges_data
                    ]
                    result["total_badges"] = len(badges_data)
                    result["total_stars"] = sum(b.get("stars", 0) for b in badges_data)
                else:
                    result["badges"] = []
                    result["total_badges"] = 0

                # Fetch submission scores by track
                scores_resp = await client.get(
                    f"{HACKERRANK_PROFILE_URL}/{username}/scores_elo",
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    }
                )

                if scores_resp.status_code == 200:
                    scores = scores_resp.json().get("models", [])
                    result["scores"] = [
                        {
                            "domain": s.get("name", ""),
                            "score": s.get("practice", {}).get("score", 0) if isinstance(s.get("practice"), dict) else 0,
                        }
                        for s in scores
                    ]
                else:
                    result["scores"] = []

        except Exception as e:
            logger.error(f"HackerRank fetch failed: {e}")
            result["error"] = str(e)

        return result

    # ─── Full Sync ────────────────────────────────────
    async def sync_all(self, user_id: int) -> Dict[str, Any]:
        """Sync data from all connected platforms for a user."""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"error": "User not found"}

        results = {}

        # LeetCode
        if user.leetcode_username:
            lc = await self.fetch_leetcode(user.leetcode_username)
            results["leetcode"] = lc
            if "error" not in lc:
                self._save_activity(user_id, "coding", {
                    "source_platform": "leetcode",
                    "total_solved": lc.get("total_solved", 0),
                    "easy": lc.get("easy", 0),
                    "medium": lc.get("medium", 0),
                    "hard": lc.get("hard", 0),
                    "contest_rating": lc.get("contest", {}).get("rating", 0),
                }, "leetcode")

        # GitHub
        if user.github_username:
            gh = await self.fetch_github(user.github_username)
            results["github"] = gh
            if "error" not in gh:
                self._save_activity(user_id, "coding", {
                    "source_platform": "github",
                    "public_repos": gh.get("public_repos", 0),
                    "total_stars": gh.get("total_stars", 0),
                    "languages": gh.get("languages", {}),
                    "recent_pushes": gh.get("recent_activity", {}).get("pushes", 0),
                }, "github")

        # HackerRank
        if user.hackerrank_username:
            hr = await self.fetch_hackerrank(user.hackerrank_username)
            results["hackerrank"] = hr
            if "error" not in hr:
                self._save_activity(user_id, "coding", {
                    "source_platform": "hackerrank",
                    "total_badges": hr.get("total_badges", 0),
                    "total_stars": hr.get("total_stars", 0),
                    "scores": hr.get("scores", []),
                }, "hackerrank")

        results["synced_at"] = datetime.utcnow().isoformat()
        return results

    def _save_activity(self, user_id: int, activity_type: str, value: dict, source: str):
        """Save a synced platform result as an Activity record."""
        activity = Activity(
            user_id=user_id,
            activity_type=activity_type,
            date=date.today(),
            value=value,
            source=source,
        )
        self.db.add(activity)
        self.db.commit()
