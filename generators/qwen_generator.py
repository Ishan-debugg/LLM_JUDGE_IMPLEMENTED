import re
from typing import Optional          # ← add this import
from providers.openrouter_provider import call_openrouter

def generate_qwen_answer(instruction: str) -> Optional[str]:
    raw = call_openrouter(instruction, "openrouter/qwen/qwen3-32b")
    if raw:
        return re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    return raw

    