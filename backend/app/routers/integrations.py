"""Dribble AI - Platform Integrations Router.

Endpoints to sync and fetch data from LeetCode, GitHub, and HackerRank.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.auth import get_current_user
from app.agents.platform_connector import PlatformConnector

router = APIRouter(prefix="/api/integrations", tags=["Platform Integrations"])


@router.post("/sync/{user_id}")
async def sync_all_platforms(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger a full sync of all connected platforms."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    connector = PlatformConnector(db)
    results = await connector.sync_all(user_id)
    return results


@router.get("/status/{user_id}")
def get_sync_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get connection status for all platforms."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    user = current_user
    return {
        "leetcode": {
            "connected": bool(user.leetcode_username),
            "username": user.leetcode_username or "",
        },
        "github": {
            "connected": bool(user.github_username),
            "username": user.github_username or "",
        },
        "hackerrank": {
            "connected": bool(user.hackerrank_username),
            "username": user.hackerrank_username or "",
        },
    }


@router.get("/leetcode/{user_id}")
async def fetch_leetcode(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch fresh LeetCode stats."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    user = current_user
    if not user.leetcode_username:
        raise HTTPException(status_code=400, detail="No LeetCode username configured. Update your profile first.")

    connector = PlatformConnector(db)
    return await connector.fetch_leetcode(user.leetcode_username)


@router.get("/github/{user_id}")
async def fetch_github(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch fresh GitHub stats."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    user = current_user
    if not user.github_username:
        raise HTTPException(status_code=400, detail="No GitHub username configured. Update your profile first.")

    connector = PlatformConnector(db)
    return await connector.fetch_github(user.github_username)


@router.get("/hackerrank/{user_id}")
async def fetch_hackerrank(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch fresh HackerRank stats."""
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    user = current_user
    if not user.hackerrank_username:
        raise HTTPException(status_code=400, detail="No HackerRank username configured. Update your profile first.")

    connector = PlatformConnector(db)
    return await connector.fetch_hackerrank(user.hackerrank_username)
