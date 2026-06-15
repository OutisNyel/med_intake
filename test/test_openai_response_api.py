import os
from dotenv import load_dotenv

from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("API_KEY"),
)

completion = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "user",
            "content": "深度思考天空为什么是蓝色的"
        }
    ]
)

msg = completion.choices[0].message
ctt = msg.content
reasoning = msg.model_extra["reasoning"]
print("raw msg\n---\n\n")
print(msg)
print("content\n---\n\n")
print(ctt)
print("reasoning\n---\n\n")
print(reasoning)
