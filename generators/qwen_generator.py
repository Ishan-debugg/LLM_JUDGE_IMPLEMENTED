from providers.groq_provider import call_groq

def generate_qwen_answer(instruction: str) -> str:
    return call_groq(instruction, "ollama/qwen3")

    