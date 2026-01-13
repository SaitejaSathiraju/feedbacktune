import requests
import time
import uuid
from typing import Optional, Dict, Any
import os
from groq import Groq

class FeedbackTune:
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        # Initialize Groq client
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        self.groq_client = Groq(api_key=api_key)

    def generate(self, prompt: str, user_id: str = "default_user", model: str = "llama-3.3-70b-versatile", conversation_history: list = None) -> Dict[str, Any]:
        """
        Calls Groq LLM for generation with context-relevant instruction injection.
        SCALABLE: Only fetches instructions relevant to the current 'prompt'.
        """
        interaction_id = str(uuid.uuid4())
        start_time = time.time()
        
        # --- SCALABLE ALIGNMENT LAYER ---
        # Fetch relevant instructions based on current prompt (RAG Lite)
        try:
            resp = requests.get(f"{self.api_url}/preferences/relevant", params={"user_id": user_id, "context": prompt, "limit": 5})
            relevant_prefs = resp.json().get("preferences", [])
        except Exception as e:
            print(f"[GQICS FeedbackTune] Warning: Could not fetch alignment data: {e}")
            relevant_prefs = []
            
        # Build system instructions
        system_instruction = "You are a highly capable AI assistant powered by GQICS FeedbackTune."
        if relevant_prefs:
            system_instruction += "\n\nCRITICAL USER PREFERENCES (Follow strictly):\n" + "\n".join([f"- {p}" for p in relevant_prefs])
        
        try:
            # Build messages
            messages = [{"role": "system", "content": system_instruction}]
            
            # Add conversation history
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current prompt
            messages.append({
                "role": "user",
                "content": prompt,
            })
            
            # Real Groq API call
            chat_completion = self.groq_client.chat.completions.create(
                messages=messages,
                model=model,
            )
            
            response_text = chat_completion.choices[0].message.content
        except Exception as e:
            response_text = f"Error calling Groq: {e}"
        
        latency = time.time() - start_time
        
        return {
            "text": response_text,
            "interaction_id": interaction_id,
            "latency": latency,
            "alignment_applied": len(relevant_prefs) > 0
        }

    def log_feedback(self, interaction_id: str, user_id: str, score: float, comments: str = None, metadata: dict = None):
        """
        Explicit feedback (Thumbs up/down, ratings, etc.).
        """
        payload = {
            "interaction_id": interaction_id,
            "user_id": user_id,
            "feedback_type": "explicit",
            "score": score,
            "comments": comments,
            "metadata": metadata or {}
        }
        try:
            requests.post(f"{self.api_url}/feedback", json=payload)
        except Exception as e:
            print(f"[GQICS FeedbackTune] Failed to log feedback: {e}")

    def log_implicit_signal(self, interaction_id: str, signal_type: str, metadata: dict = {}):
        """
        Implicit signals like 'delete', 'rapid_reprompt', etc.
        """
        payload = {
            "interaction_id": interaction_id,
            "user_id": "system", # or user_id if available
            "feedback_type": "implicit",
            "metadata": {
                "signal_type": signal_type,
                **metadata
            }
        }
        try:
            requests.post(f"{self.api_url}/feedback", json=payload)
        except Exception as e:
            print(f"[GQICS FeedbackTune] Failed to log implicit signal: {e}")
