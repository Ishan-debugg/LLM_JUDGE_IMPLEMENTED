from generators.llama_generator import generate_llama_answer
from generators.qwen_generator import generate_qwen_answer
from generators.deepseek_generator import generate_deepseek_answer

GENERATORS = {
    "llama":    generate_llama_answer,
    "qwen":     generate_qwen_answer,
    "deepseek": generate_deepseek_answer,
}
