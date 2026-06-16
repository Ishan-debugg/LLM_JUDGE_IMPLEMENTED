from providers.groq_provider import call_groq

def generate_llama_answer(instruction: str) -> str:
    return call_groq(instruction, "ollama/llama3.1")

    