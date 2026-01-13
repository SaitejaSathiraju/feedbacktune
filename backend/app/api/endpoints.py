from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from app.db import db
import asyncio
import json

router = APIRouter()

class FeedbackRequest(BaseModel):
    interaction_id: str
    user_id: str
    feedback_type: str # 'explicit', 'implicit'
    score: Optional[float] = None # -1 to 1
    comments: Optional[str] = None
    metadata: Dict[str, Any] = {}

class AlignmentRequest(BaseModel):
    prompt_template: str
    recent_feedback: list[FeedbackRequest]

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@router.post("/feedback")
async def receive_feedback(feedback: FeedbackRequest):
    # Store in database
    db.add_feedback(
        interaction_id=feedback.interaction_id,
        user_id=feedback.user_id,
        feedback_type=feedback.feedback_type,
        score=feedback.score,
        comments=feedback.comments,
        metadata=feedback.metadata
    )
    
    # Broadcast to connected clients
    await manager.broadcast({
        "type": "new_feedback",
        "data": feedback.dict()
    })
    
    print(f"Received feedback: {feedback}")
    return {"status": "accepted", "interaction_id": feedback.interaction_id}

@router.get("/stats")
async def get_stats():
    """Get aggregated feedback statistics"""
    stats = db.get_feedback_stats()
    recent = db.get_recent_feedback(limit=5)
    
    return {
        "stats": stats,
        "recent": recent
    }

@router.get("/preferences/relevant")
async def get_relevant_prefs(user_id: str, context: str, limit: int = 5):
    """
    Scalable endpoint for retrieving context-specific user instructions.
    Prevents LLM 'instruction burden' for 10,000+ rules.
    """
    relevant = db.get_relevant_preferences(user_id, context, limit)
    return {"preferences": relevant}

@router.post("/align")
async def request_alignment(request: AlignmentRequest):
    # TODO: Trigger LangGraph tuning workflow
    return {"status": "processing", "suggestion": "Pending alignment..."}

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial stats
        stats = db.get_feedback_stats()
        await websocket.send_json({"type": "initial_stats", "data": stats})
        
        # Keep connection alive
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
