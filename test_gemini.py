# test_gemini_models.py
import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")

def list_gemini_models():
    try:
        # This will show available models
        response = completion(
            model="gemini/gemini-1.5-flash",   # Try this first
            messages=[{"role": "user", "content": "Hello"}],
            api_key=GEMINI_KEY
        )
        print("✅ gemini-1.5-flash works")
    except Exception as e:
        print("❌ gemini-1.5-flash failed:", e)

    # Try latest versions
    test_models = [
        "gemini/gemini-1.5-flash-latest",
        "gemini/gemini-1.5-flash-8b",
        "gemini/gemini-1.5-pro",
        "gemini/gemini-2.0-flash-exp",
        "gemini/gemini-2.0-flash"
    ]
    
    for model in test_models:
        try:
            response = completion(
                model=model,
                messages=[{"role": "user", "content": "Say hello"}],
                api_key=GEMINI_KEY,
                timeout=30
            )
            print(f"✅ Working: {model}")
            return model  # Return the first working one
        except Exception as e:
            print(f"❌ Failed: {model} → {e}")

if __name__ == "__main__":
    list_gemini_models()