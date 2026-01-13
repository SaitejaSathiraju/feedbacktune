import sqlite3
from datetime import datetime
from typing import List, Dict, Any
import json

class FeedbackDatabase:
    def __init__(self, db_path: str = "deltaalign.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interaction_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                feedback_type TEXT NOT NULL,
                score REAL,
                comments TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # New: User preferences table for persistent memory
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                preference_key TEXT NOT NULL,
                preference_value TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, preference_key)
            )
        ''')
        
        # New: Conversation history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_feedback(self, interaction_id: str, user_id: str, 
                    feedback_type: str, score: float = None, 
                    comments: str = None, metadata: dict = None):
        """Store feedback in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO feedback (interaction_id, user_id, feedback_type, score, comments, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (interaction_id, user_id, feedback_type, score, comments, 
              json.dumps(metadata) if metadata else None))
        
        conn.commit()
        conn.close()
    
    def set_user_preference(self, user_id: str, key: str, value: str):
        """Store or update user preference"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_preferences (user_id, preference_key, preference_value, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id, preference_key) 
            DO UPDATE SET preference_value=?, updated_at=CURRENT_TIMESTAMP
        ''', (user_id, key, value, value))
        
        conn.commit()
        conn.close()
    
    def get_user_preferences(self, user_id: str) -> Dict[str, str]:
        """Retrieve all preferences for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT preference_key, preference_value
            FROM user_preferences
            WHERE user_id = ?
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        return {row[0]: row[1] for row in results}

    def get_relevant_preferences(self, user_id: str, context: str, limit: int = 10) -> List[str]:
        """
        SCALABLE RETRIEVAL (RAG LITE):
        Instead of loading 10,000 instructions, we retrieve only ones relevant to the current prompt.
        Currently uses keyword-based relevance, but designed for vector-based expansion.
        """
        all_prefs = self.get_user_preferences(user_id)
        if not all_prefs:
            return []
            
        # Advanced Filtering Strategy (Scoring)
        scored_prefs = []
        context_terms = set(context.lower().split())
        
        for key, value in all_prefs.items():
            # Calculate relevance score
            relevance = 0
            pref_terms = set(value.lower().split())
            
            # 1. Keyword overlap
            overlap = len(context_terms.intersection(pref_terms))
            relevance += overlap * 2.0
            
            # 2. Recency / Importance (Hardcoded priors for "correction" prefix)
            if "correction" in key:
                relevance += 1.0
                
            if relevance > 0:
                scored_prefs.append((relevance, value))
        
        # Sort by relevance and take top K
        scored_prefs.sort(key=lambda x: x[0], reverse=True)
        return [p[1] for p in scored_prefs[:limit]]
    
    def save_conversation_turn(self, user_id: str, session_id: str, role: str, content: str):
        """Save a conversation turn"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversation_history (user_id, session_id, role, content)
            VALUES (?, ?, ?, ?)
        ''', (user_id, session_id, role, content))
        
        conn.commit()
        conn.close()
    
    def get_conversation_history(self, user_id: str, session_id: str, limit: int = 20) -> List[Dict[str, str]]:
        """Retrieve conversation history for a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT role, content, created_at
            FROM conversation_history
            WHERE user_id = ? AND session_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, session_id, limit))
        
        results = cursor.fetchall()
        conn.close()
        
        # Reverse to get chronological order
        return [{"role": row[0], "content": row[1]} for row in reversed(results)]
    
    def get_feedback_stats(self) -> Dict[str, Any]:
        """Get aggregated feedback statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get feedback by user persona (mock persona detection for now)
        cursor.execute('''
            SELECT user_id, 
                   SUM(CASE WHEN score >= 0.5 THEN 1 ELSE 0 END) as positive,
                   SUM(CASE WHEN score < 0.5 THEN 1 ELSE 0 END) as negative
            FROM feedback
            WHERE feedback_type = 'explicit' AND score IS NOT NULL
            GROUP BY user_id
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        return {
            "personas": [
                {"name": row[0], "positive": row[1], "negative": row[2]}
                for row in results
            ]
        }
    
    def get_recent_feedback(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent feedback entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT interaction_id, user_id, feedback_type, score, comments, metadata, created_at
            FROM feedback
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                "interaction_id": row[0],
                "user_id": row[1],
                "feedback_type": row[2],
                "score": row[3],
                "comments": row[4],
                "metadata": json.loads(row[5]) if row[5] else {},
                "created_at": row[6]
            }
            for row in results
        ]

# Global database instance
db = FeedbackDatabase()
