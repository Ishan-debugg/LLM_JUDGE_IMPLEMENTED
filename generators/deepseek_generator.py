import re
from typing import Optional
from providers.openrouter_provider import call_openrouter

def generate_deepseek_answer(instruction: str) -> Optional[str]:  # ← fix return type
    raw = call_openrouter(instruction, "openrouter/deepseek/deepseek-r1")
    if not raw:                                                     # ← guard for None
        return None
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    return cleaned if cleaned else None