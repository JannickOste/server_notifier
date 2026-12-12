import os
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Environment:
    service_name: str = "notifier"
    log_level: str = "INFO"

    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None

    discord_bot_token: Optional[str] = None
    discord_channel_id: Optional[str] = None

    @classmethod
    def load(cls) -> "Environment":
        return cls(
            service_name=os.getenv("SERVICE_NAME_OVERRIDE", "notifier"),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),

            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID"),

            discord_bot_token=os.getenv("DISCORD_BOT_TOKEN"),
            discord_channel_id=os.getenv("DISCORD_CHANNEL_ID"),
        )