from typing import Optional
from providers.openrouter_provider import call_openrouter

def generate_llama_answer(instruction: str) -> Optional[str]:  # ← fix return type
    return call_openrouter(instruction, "openrouter/meta-llama/llama-3.1-8b-instruct")
    