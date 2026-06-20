import os
from typing import Optional
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
GROQ_KEY = os.getenv("GROQ_API_KEY")

def call_groq(prompt: str, model_name: str) -> Optional[str]:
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
        print(f"Groq error [{model_name}]: {e}")
        return None
        