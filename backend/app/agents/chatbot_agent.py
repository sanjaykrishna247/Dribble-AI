"""Dribble AI - Agent 5: Chatbot Agent (Ollama-powered).

Interactive AI assistant for students using local Ollama LLM.
Supports normal guidance and AI Mock Interview mode.
"""

import re
import logging
import json
from datetime import date, timedelta
from typing import Optional, Dict, Any

import httpx
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.config import settings
from app.models import (
    Activity, ChatHistory, DriftScore,
    PlacementProbability, Risk, User,
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are CareerDrift AI, a professional career coach and technical interviewer.

STUDENT CONTEXT:
- Name: {name}
- Drift: {drift_score}% ({drift_status})
- Placement Prob: {probability}%
- Target: {target_role} at {target_companies}
- Time Left: {days_remaining} days
- Critical Risk: {top_risk}

Your current mode is: {mode}

RULES:
1. If mode is "normal":
   - Answer questions about preparation, drift, and risks.
   - Be motivating but data-driven.
   - Keep responses concise (2-4 sentences).
2. If mode is "interview":
   - ACT as a technical interviewer for {target_role}.
   - Ask ONE question at a time.
   - Evaluate the student's answer briefly and move to the next question.
   - Do NOT break character.
   - Current question index: {current_q}/{total_qs}
"""

INTERVIEW_QUESTIONS = [
    "Tell me about a challenging technical project you worked on recently.",
    "How do you handle a situation where you're lagging behind on a deadline?",
    "Explain the difference between a process and a thread in simple terms.",
    "What is your strategy for optimizing a slow-running SQL query?",
    "How do you stay updated with the latest trends in {target_role}?"
]

class ChatbotAgent:
    """Agent 5: Ollama-powered chatbot with Interview Mode support."""

    def __init__(self, db: Session):
        self.db = db

    async def process_message(self, user_id: int, message: str) -> dict:
        """Process a student message and generate a response based on mode."""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"response": "User not found.", "intent": "error"}

        state = user.session_state or {"mode": "normal", "context": {}}
        intent = self._classify_intent(message, state["mode"])
        
        # Mode transitions
        if state["mode"] == "normal" and (intent == "start_interview" or "start interview" in message.lower()):
            state = {"mode": "interview", "context": {"current_q": 0, "total_qs": len(INTERVIEW_QUESTIONS), "scores": []}}
            user.session_state = state
            self.db.commit()
            response_text = f"Ready, {user.name}! I am now in Interviewer Mode. Let's start with Question 1: {INTERVIEW_QUESTIONS[0]}"
            return self._record_and_return(user_id, message, response_text, "start_interview", state["mode"])

        if state["mode"] == "interview":
            return await self._handle_interview(user, message, state)

        # Normal mode processing
        actions_triggered = {}
        if intent == "log_activity":
            actions_triggered = self._handle_activity_log(user_id, message)

        context = self._build_context(user, state)
        response_text = await self._generate_response(message, context)

        return self._record_and_return(user_id, message, response_text, intent, state["mode"], actions_triggered)

    async def _handle_interview(self, user: User, message: str, state: dict) -> dict:
        """Manage the interview question-answer flow."""
        ctx = state["context"]
        idx = ctx["current_q"]
        
        # 1. Analyze for filler words
        filler_words = ["um", "uh", "like", "you know", "actually", "basically"]
        found_fillers = {}
        total_fillers = 0
        for filler in filler_words:
            count = len(re.findall(rf'\b{re.escape(filler)}\b', message.lower()))
            if count > 0:
                found_fillers[filler] = count
                total_fillers += count
        
        word_count = len(message.split())
        fluency_score = max(0, 100 - (total_fillers / max(1, word_count) * 200)) # Simple deduction

        # 2. Evaluate answer using LLM
        eval_prompt = f"Student is applying for {user.target_role}. Question was: {INTERVIEW_QUESTIONS[idx]}. Answer: {message}. Evaluate this answer on a scale of 1-10 and provide 1 sentence of feedback."
        evaluation = await self._call_llm(eval_prompt, "You are a senior technical interviewer.")
        
        speech_metrics = {
            "filler_counts": found_fillers,
            "fluency_score": round(fluency_score, 1),
            "word_count": word_count
        }
        
        ctx["scores"].append({
            "q": INTERVIEW_QUESTIONS[idx], 
            "a": message, 
            "eval": evaluation,
            "speech_metrics": speech_metrics
        })
        
        idx += 1
        if idx < len(INTERVIEW_QUESTIONS):
            # Move to next question
            ctx["current_q"] = idx
            user.session_state = {"mode": "interview", "context": ctx}
            self.db.commit()
            
            next_q = INTERVIEW_QUESTIONS[idx].format(target_role=user.target_role)
            response_text = f"Thank you. {evaluation}\n\nNext question ({idx+1}/{len(INTERVIEW_QUESTIONS)}): {next_q}"
            return self._record_and_return(user.id, message, response_text, "interview_answer", "interview", {}, speech_metrics, sentiment="neutral")
        else:
            # Interview complete
            # 3. Analyze Sentiment (Frustration detection for burnout)
            sentiment = "neutral"
            lower_msg = message.lower()
            if any(w in lower_msg for w in ["stuck", "can't", "hard", "difficult", "impossible", "quit", "tired", "frustrated"]):
                sentiment = "frustrated"
            elif any(w in lower_msg for w in ["great", "easy", "solved", "happy", "yes", "thanks"]):
                sentiment = "positive"

            user.session_state = {"mode": "normal", "context": {}}
            self.db.commit()
            
            summary_prompt = f"The interview is over. Here are the scores: {json.dumps(ctx['scores'])}. Provide a final 2-sentence feedback summary and a total percentage score."
            summary = await self._call_llm(summary_prompt, "You are a helpful career coach.")
            
            response_text = f"Interview Complete! 🏁\n\n{summary}\n\nI have switched back to normal mode. Type 'start interview' whenever you want to practice again."
            return self._record_and_return(user.id, message, response_text, "interview_complete", "normal", {}, {"interview_summary": ctx["scores"]}, sentiment)

    def _classify_intent(self, message: str, mode: str) -> str:
        if mode == "interview": return "interview_answer"
        msg = message.lower()
        if "start interview" in msg: return "start_interview"
        if any(w in msg for w in ["solved", "completed", "did", "finished"]): return "log_activity"
        if any(w in msg for w in ["recommend", "should i", "plan", "suggest"]): return "recommendation"
        return "question"

    def _build_context(self, user: User, state: dict) -> dict:
        drift = self.db.query(DriftScore).filter(DriftScore.user_id == user.id).order_by(desc(DriftScore.date)).first()
        prob = self.db.query(PlacementProbability).filter(PlacementProbability.user_id == user.id).order_by(desc(PlacementProbability.date)).first()
        top_risk = self.db.query(Risk).filter(Risk.user_id == user.id, Risk.resolved == False).first()
        days_remaining = (user.placement_timeline - date.today()).days if user.placement_timeline else "N/A"

        return {
            "name": user.name,
            "drift_score": f"{drift.drift_score:.0f}" if drift else "N/A",
            "drift_status": drift.status if drift else "unknown",
            "probability": f"{prob.probability:.0f}" if prob else "N/A",
            "target_role": user.target_role or "Not set",
            "target_companies": ", ".join(user.target_companies or ["Not set"]),
            "days_remaining": days_remaining,
            "top_risk": f"{top_risk.risk_type}: {top_risk.description[:80]}" if top_risk else "None",
            "mode": state["mode"],
            "current_q": state["context"].get("current_q", 0) + 1,
            "total_qs": state["context"].get("total_qs", 0)
        }

    async def _generate_response(self, message: str, context: dict) -> str:
        system = SYSTEM_PROMPT.format(**context)
        return await self._call_llm(message, system)

    async def _call_llm(self, prompt: str, system: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": settings.OLLAMA_MODEL,
                        "prompt": prompt,
                        "system": system,
                        "stream": False,
                        "options": {"temperature": 0.7, "num_predict": 300},
                    },
                )
                if resp.status_code == 200:
                    return resp.json().get("response", "I'm having trouble thinking clearly right now. Try again?")
        except Exception as e:
            logger.error(f"Ollama error: {e}")
        return "Chatbot service is currently unavailable. Please ensure Ollama is running."

    def _record_and_return(self, user_id: int, msg: str, resp: str, intent: str, mode: str, actions: dict = {}, metadata: dict = {}, sentiment: str = "neutral") -> dict:
        chat_entry = ChatHistory(
            user_id=user_id, message=msg, response=resp,
            intent=intent, session_mode=mode, actions_triggered=actions,
            session_metadata=metadata, sentiment=sentiment
        )
        self.db.add(chat_entry)
        self.db.commit()
        return {"response": resp, "intent": intent, "actions_triggered": actions, "session_metadata": metadata, "sentiment": sentiment}

    def _handle_activity_log(self, user_id: int, message: str) -> dict:
        numbers = re.findall(r'\d+', message)
        count = int(numbers[0]) if numbers else 1
        for _ in range(min(count, 5)): # Cap at 5 for chatbot safety
            self.db.add(Activity(
                user_id=user_id, activity_type="coding", date=date.today(),
                value={"platform": "manual", "difficulty": "medium", "solved": True},
                source="chatbot",
            ))
        self.db.commit()
        return {"logged": "coding", "count": count}

