

from dataclasses import dataclass


@dataclass(frozen=True)
class TelegramCredentials: 
    token:str
    channel:str