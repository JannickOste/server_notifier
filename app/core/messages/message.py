from dataclasses import dataclass
from typing import Any, Literal, Optional, TypeAlias


MessageType: TypeAlias = Literal["mail", "chat", "webhook"]


@dataclass(frozen=True)
class Message:
    message_type: str
    html: str
    
    type: Optional[MessageType] = None