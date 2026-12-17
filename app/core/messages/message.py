from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Message:
    message_type: str
    html: str