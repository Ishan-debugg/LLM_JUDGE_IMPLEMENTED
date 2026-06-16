from litellm import completion

def test_model(model_name, prompt):
    try:
        response = completion(
            model=model_name,
            messages=[{"role": "user", "content": prompt}]
        )

        print("\n" + "="*50)
        print("MODEL:", model_name)
        print("-"*50)
        print(response["choices"][0]["message"]["content"])
        print("="*50)

    except Exception as e:
        print("\nFAILED:", model_name)
        print("ERROR:", e)


prompt = "Explain transformers in 3 lines"

models = [
    "groq/llama3-8b-8192",
    "groq/deepseek-r1-distill-llama-70b",
    "gemini/gemini-1.5-flash",
    "ollama/llama3.1"
]

for m in models:
    test_model(m, prompt)