import os
import time
from typing import Optional
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")

def call_gemini(prompt: str, system: str = None) -> Optional[str]:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        # Try Gemini API first
        time.sleep(4)
        response = completion(
            model="gemini/gemini-1.5-flash",
            messages=messages,
            api_key=GEMINI_KEY,
            timeout=60,
        )
        return response.choices[0].message.content or ""
    except Exception:
        try:
            # Fallback to local Ollama gemma3
            response = completion(
                model="ollama/gemma3",
                messages=messages,
                api_base="http://localhost:11434",
                timeout=120,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            print(f"Gemini error: {e}")
            return None

            