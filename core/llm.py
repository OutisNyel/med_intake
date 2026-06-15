import os
from typing import (
    Optional,
    AsyncIterator,
    List,
    Dict,
)

from .exceptions import LLMException
from .llm_adapter import BaseLLMAdapter, create_adapter
from .llm_response import StreamStats


class LLM:
    """
    Unified Language Model
    """

    def __init__(
        self,
        *,
        model: Optional[str],
        api_key: Optional[str],
        base_url: Optional[str],
        temperature: float = 0.7,
        max_tokens: Optional[int],
        timeout: Optional[int],
    ):
        """
        Constructor of LLM client

        :param model:
        :param api_key:
        :param base_url:
        :param temperature:
        :param max_tokens:
        :param timeout: 秒
        """
        self.model = model or os.getenv("MODEL")
        self.api_key = api_key or os.getenv("API_KEY")
        self.base_url = base_url or os.getenv("BASE_URL")

        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

        if not self.model:
            raise LLMException("必须提供模型名称或者配置 MODEL 环境变量")
        if not self.api_key:
            raise LLMException("必须提供 API 密钥或者配置 API_KEY 环境变量")
        if not self.base_url:
            raise LLMException("必须提供服务地址或者配置 BASE_URL 环境变量")

        self._adapter: BaseLLMAdapter = create_adapter(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
            model=self.model,
        )

        self.last_call_stats: Optional[StreamStats] = None

    def invoke(self, messages, **kwargs):
        pass

    async def async_stream_invoke(
            self,
            messages: List[Dict[str, str]],
            **kwargs,
    ) -> AsyncIterator[str]:
        """

        :param messages:
        :param kwargs:

        :yield:
            str: 流式响应片段

        :example:
            async for chunk in llm.async_stream_invoke(messages):
                print(chunk, end='', flush=True)
        """

        async for chunk in self._adapter.async_stream_invoke(messages, **kwargs):
            yield chunk

        if hasattr(self, "last_stats"):
            self.last_call_stats = self._adapter.last_stats