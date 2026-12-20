
import os
from typing import Optional

from app.api.discord.discord_credentials import DiscordCredentials
from app.api.telegram.telegram_credentials import TelegramCredentials


class Environment:

    service_name: str = "notifier"
    log_level: str = "INFO"

    discord: Optional[DiscordCredentials] = None
    telegram: Optional[TelegramCredentials] = None
    
    def __init__(self) -> None:
        raise RuntimeError("Environment instance not allowed")

    @staticmethod
    def __load_discord_credentials() -> Optional[DiscordCredentials]:
        token = os.getenv("DISCORD_BOT_TOKEN")
        channel = os.getenv("DISCORD_CHANNEL_ID")

        if not token or not channel:
            return None

        return DiscordCredentials(
            channel=channel,
            token=token,
        )
        
    @staticmethod
    def __load_telegram_credentials() -> Optional[TelegramCredentials]: 
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        channel = os.getenv("TELEGRAM_CHAT_ID")

        print((token, channel))
        if not token or not channel:
            return None
        
        return TelegramCredentials(
            token=token,
            channel=channel
        )


    @staticmethod
    def load() -> None:
        Environment.service_name = os.getenv(
            "SERVICE_NAME_OVERRIDE", "notifier"
        )

        Environment.log_level = os.getenv(
            "LOG_LEVEL", "INFO"
        ).upper()

        Environment.telegram = Environment.__load_telegram_credentials()
        Environment.discord = Environment.__load_discord_credentials()