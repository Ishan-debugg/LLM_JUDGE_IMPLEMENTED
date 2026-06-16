import os
import time
from typing import Optional
from dotenv import load_dotenv
import litellm

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY   = os.getenv("GROQ_API_KEY")

def call_gemini(prompt: str, system: Optional[str] = None) -> Optional[str]:
    messages = []
    if system is not None:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    # Try Gemini first
    try:
        time.sleep(4)
        response = litellm.completion(
            model="gemini/gemini-1.5-flash",
            messages=messages,
            api_key=GEMINI_KEY,
            timeout=60,
        )
        return response.choices[0].message.content or ""
    except Exception:
        pass

    # Fallback: Groq llama-3.3-70b (confirmed working)
    try:
        response = litellm.completion(
            model="groq/llama-3.3-70b-versatile",
            messages=messages,
            api_key=GROQ_KEY,
            timeout=60,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        print(f"Gemini error: {e}")
        return None

        