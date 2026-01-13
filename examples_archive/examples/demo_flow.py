import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sdk import DeltaClient
import time
import random

def main():
    client = DeltaClient(api_url="http://localhost:8000")
    
    print("🤖 Simulating User Interaction...")
    
    # 1. Simulate Generation
    prompt = "Explain quantum computing in 5 words."
    print(f"\nUser Prompt: {prompt}")
    
    result = client.generate(prompt)
    print(f"Agent Response: {result['text']}")
    print(f"Interaction ID: {result['interaction_id']}")
    
    # 2. Simulate User Feedback (Explicit)
    # Let's say the user thinks it's too simple
    score = 0.4 
    comments = "Too simple, I needed more detail."
    print(f"\n📝 Sending Feedback: Score={score}, Comment='{comments}'")
    
    client.log_feedback(
        interaction_id=result['interaction_id'],
        user_id="user_beta_01",
        score=score,
        comments=comments
    )
    
    # 3. Simulate Implicit Signal (e.g., user re-prompts quickly)
    print("\n⚡ Sending Implicit Signal: Rapid Re-prompt")
    client.log_implicit_signal(
        interaction_id=result['interaction_id'],
        signal_type="rapid_reprompt",
        metadata={"new_prompt_length": 15}
    )
    
    print("\n✅ Simulation Complete! Check backend logs.")

if __name__ == "__main__":
    main()
