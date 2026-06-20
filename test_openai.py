# test_deepseek.py
import os
from dotenv import load_dotenv
from litellm import completion
import re

load_dotenv()

def test_deepseek_r1(instruction: str):
    print(f"\n🔍 Testing DeepSeek R1 with prompt:\n{instruction}\n")
    
    try:
        response = completion(
            model="openrouter/deepseek/deepseek-r1",
            messages=[{"role": "user", "content": instruction}],
            extra_headers={
                "HTTP-Referer": "http://localhost",
                "X-Title": "LLM_JUDGE_Test"
            },
            temperature=0.7
        )
        
        raw_output = response.choices[0].message.content
        cleaned = re.sub(r"<think>.*?</think>", "", raw_output, flags=re.DOTALL).strip()
        
        print("✅ DeepSeek R1 Response:")
        print("="*60)
        print(cleaned)
        print("="*60)
        return cleaned
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


if __name__ == "__main__":
    test_prompt = "Explain the difference between a neural network and a transformer in simple terms."
    test_deepseek_r1(test_prompt)
    