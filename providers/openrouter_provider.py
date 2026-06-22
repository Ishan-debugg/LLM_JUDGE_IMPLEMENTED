import os, time
from typing import Optional
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MAX_TOKENS = int(os.getenv("OPENROUTER_MAX_TOKENS", "512"))  # configurable

def call_openrouter(prompt: str, model_name: str, retries: int = 3) -> Optional[str]:
    for attempt in range(retries):
        try:
            response = completion(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                api_key=OPENROUTER_KEY,
                extra_headers={
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "LLM_JUDGE"
                },
                temperature=0.5,
                max_tokens=OPENROUTER_MAX_TOKENS,  # ← lowered, configurable
                timeout=90,
            )
            raw = response.choices[0].message.content
            return raw.strip() if raw and raw.strip() else None

        except Exception as e:
            err = str(e)
            # Rate limit → wait and retry
            if "429" in err or "rate_limit" in err.lower():
                wait = 2 ** attempt * 5   # 5s, 10s, 20s
                print(f"  ⏳ Rate limited [{model_name}], retrying in {wait}s...")
                time.sleep(wait)
                continue
            # Insufficient credits → no point retrying
            if "402" in err or "credits" in err.lower():
                print(f"  💳 Insufficient credits [{model_name}] — skipping")
                return None
            print(f"  ❌ OpenRouter error [{model_name}]: {e}")
            return None
    return None