

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class DiscordCredentials:
    token: Optional[str] = None
    channel: Optional[str] = None