import re
from litellm import completion

def generate_deepseek_answer(instruction: str) -> str | None:
    try:
        response = completion(
            model="openrouter/deepseek/deepseek-r1",
            messages=[{"role": "user", "content": instruction}],
            extra_headers={
                "HTTP-Referer": "http://localhost",
                "X-Title": "LLM_JUDGE"
            },
            temperature=0.5,
            max_tokens=2048,
            timeout=90,
        )
        raw = response.choices[0].message.content
        if not raw or not raw.strip():
            print(f"  ⚠️  DeepSeek R1 returned empty content")
            return None

        cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
        if not cleaned:
            print(f"  ⚠️  DeepSeek R1 response was only <think> tags, nothing left after stripping")
            return None
        return cleaned

    except Exception as e:
        print(f"  ❌ DeepSeek R1 (OpenRouter) error: {e}")
        return None
        