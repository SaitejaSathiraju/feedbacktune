import sys
import os
import uuid
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sdk import FeedbackTune
from dotenv import load_dotenv
from backend.app.db import db

# Load environment variables
load_dotenv()

def detect_correction(user_input):
    """Detect if user is correcting the bot (implicit negative feedback)"""
    correction_keywords = ['again', 'still', 'should be', 'not', 'wrong', 'incorrect', 'mentioned', 'from now', 'from next time', 'make sure']
    return any(keyword in user_input.lower() for keyword in correction_keywords)

def main():
    print("\n" + "="*60)
    print("🤖 GQICS FeedbackTune - Advanced Agent Dashboard")
    print("=" * 60)
    print("Type 'exit' to quit | 'reset' to clear history\n")
    
    client = FeedbackTune()
    user_id = input("Enter User ID (default: 'expert_user'): ").strip() or "expert_user"
    
    conversation_history = []
    
    while True:
        user_input = input("You: ").strip()
        if not user_input or user_input.lower() == 'exit': break
            
        if user_input.lower() == 'reset':
            conversation_history = []
            print("🔄 Context Reset!\n")
            continue
        
        # Detect Correction -> Store as Preference
        if detect_correction(user_input):
            print("⚠️  [GQICS] Negative Alignment Detected. Auto-learning preference...")
            db.set_user_preference(user_id, f"auto_pref_{int(time.time())}", user_input)
        
        # Generate -> SDK now handles SCALABLE preference retrieval automatically!
        print("🤔 GQICS is aligning...")
        result = client.generate(user_input, user_id=user_id, conversation_history=conversation_history)
        
        # Display
        print(f"\n🤖 Agent: {result['text']}")
        print(f"📡 Alignment Status: {'TRUE (Scalable RAG applied)' if result.get('alignment_applied') else 'Standard'}")
        print(f"⏱️  Latency: {result['latency']:.2f}s\n")
        
        conversation_history.append({"role": "user", "content": user_input})
        conversation_history.append({"role": "assistant", "content": result['text']})

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
