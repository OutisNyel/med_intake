import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any, List, Dict, Iterable, AsyncIterable, Optional

from .llm_response import StreamStats
from .exceptions import LLMException
from .llm_response import LLMResponse


class BaseLLMAdapter(ABC):

    def __init__(
            self,
            * ,
            api_key: str,
            base_url: str,
            timeout: int,
            model: str,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.model = model
        self._client = None
        self._async_client = None
        self.last_stats: Optional[StreamStats] = None

    @abstractmethod
    def create_client(self) -> Any:
        pass

    @abstractmethod
    def create_async_client(self) -> Any:
        pass

    @abstractmethod
    def invoke(self, messages: List[Dict], **kwargs) -> LLMResponse:
        pass

    @abstractmethod
    def stream_invoke(self, messages: List[Dict], **kwargs)-> Iterable[str]:
        pass

    @abstractmethod
    async def async_stream_invoke(self, messages: List[Dict], **kwargs) -> AsyncIterable[str]:
        queue = asyncio.Queue()
        loop = asyncio.get_running_loop()

        def _stream_to_queue():
            try:
                for chunk in self.stream_invoke(messages, **kwargs):
                    asyncio.run_coroutine_threadsafe(queue.put(chunk), loop)
            except Exception as e:
                asyncio.run_coroutine_threadsafe(queue.put(e), loop)
            finally:
                # None
                asyncio.run_coroutine_threadsafe(queue.put(None), loop)

        loop.run_in_executor(None, _stream_to_queue)

        while True:
            chunk = await queue.get()
            if chunk is None:
                break
            if isinstance(chunk, Exception):
                raise chunk
            yield chunk

class OpenRouterAdapter(BaseLLMAdapter):
    """https://openrouter.ai/api/v1"""
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

    def create_client(self) -> Any:
        from openai import OpenAI

        return OpenAI(
            api_key=self.api_key,
            base_url=self.OPENROUTER_BASE_URL,
            timeout=self.timeout,
        )

    def create_async_client(self) -> Any:
        from openai import AsyncOpenAI

        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
        )

    def invoke(self, messages: List[Dict], **kwargs) -> LLMResponse:
        if not self._client:
            self._client = self.create_client()

        start_time = time.perf_counter()

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                **kwargs,
            )

            latency_ms = int((time.perf_counter() - start_time) * 1000)

            choice = response.choice[0]
            messages = choice.message
            content = messages.content or ""
            reasoning_content = None

            # Has REASONING output
            if hasattr(messages, "model_extra") and messages.model_extra.get("reasoning"):
                reasoning_content = messages.model_extra.get("reasoning")

            usage = {}
            if hasattr(response, "usage") and response.usage:
                usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completions_tokens": response.usage.completions,
                    "total_tokens": response.usage.total_tokens,
                }

            return LLMResponse(
                content=content,
                model=response.model,
                usage=usage,
                latency_ms=latency_ms,
                reasoning_content=reasoning_content,
            )

        except Exception as e:
            raise LLMException(f"OpenRouter API 调用失败：{str(e)}")

    def stream_invoke(self, messages: List[Dict], **kwargs) -> Iterable[str]:
        if not self._client:
            self._client = self.create_client()

        start_time = time.perf_counter()

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                **kwargs,
            )

            reasoning_content = None
            usage = {}

            for chunk in response:
                choices = getattr(chunk, "choices", None)
                if choices:
                    delta = getattr(choices[0], "delta", None)
                    if delta is not None:
                        content = getattr(delta, "content", None)
                        if content:
                            yield content

                        model_extra = getattr(delta, "model_extra", None) or {}
                        reasoning_delta = model_extra.get("reasoning") or ""
                        if reasoning_delta:
                            if reasoning_content is None:
                                reasoning_content = ""
                            reasoning_content += reasoning_delta

                chunk_usage = getattr(chunk, "usage", None)
                if chunk_usage:
                    prompt_tokens = (
                        getattr(chunk_usage, "prompt_tokens", None)
                        or getattr(chunk_usage, "input_tokens", None)
                        or 0
                    )
                    completion_tokens = (
                        getattr(chunk_usage, "completion_tokens", None)
                        or getattr(chunk_usage, "completions", None)
                        or getattr(chunk_usage, "output_tokens", None)
                        or 0
                    )
                    total_tokens = (
                        getattr(chunk_usage, "total_tokens", None)
                        or prompt_tokens + completion_tokens
                    )
                    usage = {
                        "prompt_tokens": prompt_tokens,
                        "completion_tokens": completion_tokens,
                        "total_tokens": total_tokens,
                    }

            latency_ms = int((time.perf_counter() - start_time) * 1000)

            self.last_stats = StreamStats(
                model=self.model,
                usage=usage,
                latency_ms=latency_ms,
                reasoning_content=reasoning_content,
            )

        except Exception as e:
            raise LLMException(f"OpenRouter API 流式调用失败：{str(e)}")

    async def async_stream_invoke(self, messages: List[Dict], **kwargs) -> AsyncIterable[str]:
        if not self._async_client:
            self._async_client = self.create_async_client()

        start_time = time.perf_counter()

        try:
            response = await self._async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                **kwargs,
            )

            collected_content = []
            reasoning_content = None
            usage = {}

            # Get CONTENT
            async for chunk in response:
                # Get CONTENT and REASONING_CONTENT
                delta = chunk.choices[0].delta or None
                if delta:
                    content = delta.content or None
                    if content:
                        collected_content.append(content)
                        yield content

                    reasoning_delta = (delta.model_extra or {}).get("reasoning") or ""
                    reasoning_content += reasoning_delta

                # Get USAGE
                if hasattr(chunk, "usage") and chunk.usage:
                    usage = {
                        "prompt_tokens": chunk.usage.prompt_tokens,
                        "completions_tokens": chunk.usage.completions,
                        "total_tokens": chunk.usage.total_tokens,
                    }

            latency_ms = int((time.perf_counter() - start_time) * 1000)

            self.last_stats = StreamStats(
                model=self.model,
                usage=usage,
                latency_ms=latency_ms,
                reasoning_content=reasoning_content,
            )

        except Exception as e:
            raise LLMException(f"OpenRouter API 异步流式调用失败：{str(e)}")


    def invoke_with_tools(self):
        pass

def create_adapter(
        api_key: str,
        base_url: str,
        timeout: int,
        model: str,
) -> BaseLLMAdapter:
    base_url_lower = base_url.lower()

    if "openrouter.ai" in base_url_lower:
        return OpenRouterAdapter(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            model=model,
        )
    return OpenRouterAdapter(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            model=model,
    )
