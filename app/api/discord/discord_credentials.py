

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class DiscordCredentials:
    token: str
    channel: str