from providers.groq_provider import call_groq

def generate_deepseek_answer(instruction: str) -> str:
    return call_groq(instruction, "groq/llama-3.1-8b-instant")
    

    