from dataclasses import field, dataclass
from typing import Dict, Optional


@dataclass
class LLMResponse:
    content: str
    model: str
    usage: Dict[str, int] = field(default_factory=dict)
    latency_ms: int = 0
    reasoning_content: Optional[str] = None

    def __str__(self) -> str:
        return self.content

    def __repr__(self) -> str:
        parts = [
            f"LLMResponse(model={self.model}",
            f"usage={self.usage}",
            f"latency_ms={self.latency_ms})",
            f"content len={len(self.content)}",
        ]
        if self.reasoning_content:
            parts.append(f"reasoning_content={self.reasoning_content}")
        return ", ".join(parts)

    def to_dict(self) -> Dict:
        result = {
            "content": self.content,
            "model": self.model,
            "usage": self.usage,
            "latency_ms": self.latency_ms
        }
        if self.reasoning_content:
            result["reasoning_content"] = self.reasoning_content
        return result

@dataclass
class StreamStats:
    """
    流式调用的统计信息

    在流式调用结束后可通过 llm.last_call_stats 获取
    """

    model: str

    usage: Dict[str, int] = field(default_factory=dict)

    latency_ms: int = 0

    reasoning_content: Optional[str] = None

    def to_dict(self) -> Dict:
        result = {
            "model": self.model,
            "usage": self.usage,
            "latency_ms": self.latency_ms
        }
        if self.reasoning_content:
            result["reasoning_content"] = self.reasoning_content

        return result