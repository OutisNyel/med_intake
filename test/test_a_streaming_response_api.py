import asyncio
import os
import sys
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

async def foo():
    aclient = AsyncOpenAI(
        api_key=os.getenv("API_KEY"),
        base_url="https://openrouter.ai/api/v1",
    )
    try:
        response = await aclient.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": "深度思考天空为什么是蓝色的"
                }
            ],
            stream=True
        )

        async for chunk in response:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta
            content = delta.content or ""
            reasoning = (delta.model_extra or {}).get("reasoning", "") or ""
            yield content, reasoning

    except Exception as e:
        raise e

async def main():
    content_parts = []
    reasoning_parts = []

    async for content_chunk, reasoning_chunk in foo():
        content_parts.append(content_chunk)
        reasoning_parts.append(reasoning_chunk)

    content = "".join(content_parts)
    reasoning = "".join(reasoning_parts)

    print("reasoning\n---\n")
    print(reasoning)
    print("content\n---\n")
    print(content)

if __name__ == '__main__':
    asyncio.run(main())
