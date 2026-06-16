import os

from dotenv import load_dotenv
from litellm import completion

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found")
    exit()

print("Gemini API key loaded")

response = completion(

    model="gemini/gemini-2.5-flash",

    messages=[

        {
            "role": "user",

            "content": "Reply with only: Gemini Connected"
        }

    ],

    api_key=api_key

)

print(response.choices[0].message.content)