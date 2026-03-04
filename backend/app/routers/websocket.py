"""Dribble AI - WebSocket Router for real-time updates."""

import json
import asyncio
from typing import Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["WebSocket"])

# Active WebSocket connections: user_id -> WebSocket
active_connections: Dict[int, WebSocket] = {}


async def notify_user_ws(user_id: int, event_type: str, data: dict):
    """Send a real-time notification to a connected user."""
    ws = active_connections.get(user_id)
    if ws:
        try:
            await ws.send_json({
                "event": event_type,
                "data": data,
            })
        except Exception:
            # Connection may be closed
            active_connections.pop(user_id, None)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    active_connections[user_id] = websocket

    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "event": "connected",
            "data": {"user_id": user_id, "message": "Connected to Dribble AI real-time updates"},
        })

        # Keep connection alive
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                # Handle ping/pong for keepalive
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                # Send heartbeat
                try:
                    await websocket.send_json({"event": "heartbeat", "data": {}})
                except Exception:
                    break

    except WebSocketDisconnect:
        pass
    finally:
        active_connections.pop(user_id, None)
