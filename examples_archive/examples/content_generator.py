import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sdk import DeltaClient
from dotenv import load_dotenv

load_dotenv()

def main():
    print("✍️  Content Generator with DeltaAlign")
    print("=" * 50)
    
    client = DeltaClient()
    user_id = "content_creator_1"
    
    while True:
        topic = input("\nEnter blog post topic (or 'exit'): ").strip()
        if topic.lower() == 'exit':
            break
        
        # Generate content
        prompt = f"Write a short, engaging blog post about: {topic}\n\nKeep it under 200 words."
        result = client.generate(prompt)
        
        print(f"\n📝 Generated Content:\n{'-'*50}\n{result['text']}\n{'-'*50}\n")
        
        # Track regenerations as implicit negative signal
        action = input("(r)egenerate, (g)ood, (b)ad, or (s)kip? ").strip().lower()
        
        if action == 'r':
            client.log_implicit_signal(
                result["interaction_id"],
                "regeneration_request",
                metadata={"reason": "user_requested_regenerate"}
            )
            print("🔄 Logged regeneration signal (implicit negative)")
            # Could actually regenerate here
            
        elif action == 'g':
            client.log_feedback(result["interaction_id"], user_id, score=1.0, comments="Good content")
            print("✅ Positive feedback logged!")
            
        elif action == 'b':
            issue = input("What was the issue? (tone/length/accuracy/other): ").strip()
            client.log_feedback(
                result["interaction_id"], 
                user_id, 
                score=0.0, 
                comments=f"Issue: {issue}",
                metadata={"issue_type": issue}
            )
            print("✅ Negative feedback logged!")

if __name__ == "__main__":
    main()
