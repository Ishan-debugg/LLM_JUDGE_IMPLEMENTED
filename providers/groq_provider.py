import os
from typing import Optional
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

GROQ_KEY = os.getenv("GROQ_API_KEY")

def call_groq(prompt: str, model_name: str) -> Optional[str]:
    try:
        kwargs = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "timeout": 120,
        }
        if model_name.startswith("ollama/"):
            kwargs["api_base"] = "http://localhost:11434"
        else:
            kwargs["api_key"] = GROQ_KEY

        response = completion(**kwargs)
        return response.choices[0].message.content or ""
    except Exception as e:
        print(f"Groq error [{model_name}]: {e}")
        return None

        