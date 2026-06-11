from datetime import datetime
from typing import (
    Literal,
    Any,
    Dict,
    Optional,
)
from pydantic import BaseModel, Field

MessageRole = Literal["user", "assistant", "system", "tool", "summary"]

class Message(BaseModel):
    content: str
    role: MessageRole
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to OpenAI API style dict."""
        return {
            "content": self.content,
            "role": self.role,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        timestamp_value: object = data.get("timestamp")

        if isinstance(timestamp_value, str):
            timestamp = datetime.fromisoformat(timestamp_value)
        elif isinstance(timestamp_value, datetime):
            timestamp = timestamp_value
        elif timestamp_value is None:
            return cls(
                content=data["content"],
                role=data["role"],
                metadata=data.get("metadata"),
            )
        else:
            raise TypeError("timestamp must be a datetime, ISO datetime string, or None")

        return cls(
            content=data["content"],
            role=data["role"],
            timestamp=timestamp,
            metadata=data.get("metadata"),
        )

    def to_text(self) -> str:
        return f"{self.content} {self.role}"

    def __str__(self) -> str:
        return f"{self.content} {self.role}"
