import os, time
from typing import Optional
from dotenv import load_dotenv
import litellm

load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini/gemini-2.0-flash")

def call_gemini(prompt: str, system: Optional[str] = None, retries: int = 2) -> Optional[str]:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    for attempt in range(retries):
        try:
            response = litellm.completion(
                model=GEMINI_MODEL,
                messages=messages,
                api_key=GEMINI_KEY,
                timeout=60,
                temperature=0.4,
            )
            return response.choices[0].message.content or ""

        except Exception as e:
            err = str(e)
            if "429" in err or "quota" in err.lower() or "rate" in err.lower():
                wait = 60 + (2 ** attempt * 10)   # 60s, 80s — clears the 1-min rate window
                print(f"  ⏳ Gemini rate limited, retrying in {wait}s...")
                time.sleep(wait)
                continue
            print(f"  ❌ Gemini error: {e}")
            return None
    return None
    