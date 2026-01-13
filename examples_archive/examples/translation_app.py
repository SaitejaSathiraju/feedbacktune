import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sdk import DeltaClient
from dotenv import load_dotenv

load_dotenv()

def main():
    print("🌐 Translation App with DeltaAlign")
    print("=" * 50)
    
    client = DeltaClient()
    user_id = "translator_user_1"
    
    while True:
        text = input("\nEnter text to translate (or 'exit'): ").strip()
        if text.lower() == 'exit':
            break
            
        target_lang = input("Target language: ").strip()
        
        # Generate translation
        prompt = f"Translate the following text to {target_lang}. Only provide the translation, nothing else:\n\n{text}"
        result = client.generate(prompt)
        
        print(f"\n🌐 Translation: {result['text']}\n")
        
        # Quick feedback
        feedback = input("Was this translation good? (y/n/skip): ").strip().lower()
        
        if feedback == 'y':
            client.log_feedback(result["interaction_id"], user_id, score=1.0, comments="Good translation")
            print("✅ Positive feedback logged!")
        elif feedback == 'n':
            reason = input("What was wrong? ").strip()
            client.log_feedback(result["interaction_id"], user_id, score=0.0, comments=f"Bad translation: {reason}")
            print("✅ Negative feedback logged!")
        else:
            print("⏭️  Skipped")

if __name__ == "__main__":
    main()
