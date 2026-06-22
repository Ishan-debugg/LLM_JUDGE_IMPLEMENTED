import os, time
from typing import Optional
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
GROQ_KEY = os.getenv("GROQ_API_KEY")

def call_groq(prompt: str, model_name: str, retries: int = 3) -> Optional[str]:
    for attempt in range(retries):
        try:
            response = completion(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                api_key=GROQ_KEY,
                timeout=60,
                temperature=0.4,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                wait = 2 ** attempt * 5
                print(f"  ⏳ Groq rate limited, retrying in {wait}s...")
                time.sleep(wait)
                continue
            print(f"  ❌ Groq error [{model_name}]: {e}")
            return None
    return None
    