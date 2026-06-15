import asyncio
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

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
            yield chunk

    except Exception as e:
        raise e

async def main():
    chunk_list = []
    async for chunk in foo():
        chunk_list.append(chunk)

    print(f"received {len(chunk_list)} chunks")

if __name__ == '__main__':
    asyncio.run(main())
