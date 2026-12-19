from typing import Optional
import re
from html import unescape

from app.core.config.environment import Environment
from app.api.discord.discord_api import DiscordAPI
from app.api.discord.discord_credentials import DiscordCredentials
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase




class DiscordMessageDispatcher(MessageDispatcherBase):
    type = "chat"
    __credentials: Optional[DiscordCredentials] = None
    __initialized: bool = False
    
    async def initialize(self) -> None:
        env = Environment.load()
        credentials = DiscordCredentials(
            channel=env.discord_channel_id,
            token=env.discord_bot_token
        )
        
        try:
            current_bot = await DiscordAPI.get_current_bot(credentials.token)
        except Exception as e:
            raise ValueError("Invalid discord token")
        
        try:
            current_channel = await DiscordAPI.get_channel(credentials.token, credentials.channel)
        except Exception as e:
            raise ValueError("Invalid discord channel ID")
        
        self.__credentials = credentials
        self.__initialized = True
        
    def __format_message(self, message: str):
        replacements = {
            r"<\s*(b|strong)\s*>": "**",
            r"<\s*/\s*(b|strong)\s*>": "**",
            r"<\s*(i|em)\s*>": "*",
            r"<\s*/\s*(i|em)\s*>": "*",
            r"<\s*u\s*>": "__",
            r"<\s*/\s*u\s*>": "__",
            r"<\s*(s|strike|del)\s*>": "~~",
            r"<\s*/\s*(s|strike|del)\s*>": "~~",
            r"<\s*code\s*>": "`",
            r"<\s*/\s*code\s*>": "`",
            r"<\s*br\s*/?\s*>": "\n",
        }
        for pattern, replacement in replacements.items():
            message = re.sub(
                pattern,
                replacement,
                message,
                flags=re.IGNORECASE,
            )
            
        message = re.sub(
            r"<\s*/?\s*p\s*>",
            "\n",
            message,
            flags=re.IGNORECASE,
        )
        
        message = re.sub(r"<[^>]+>", "", message)
        return unescape(message).strip()
    
    async def dispatch(self, htmlPayload: str) -> None:
        if not self.__initialized:
            raise RuntimeError(f"Instance not initialized, run: initialize() before function")
        
        if not self.__credentials:
            raise ValueError("No credentials found for discord")
        
        await DiscordAPI.send_message(
            token=self.__credentials.token, 
            channel_id=self.__credentials.channel, 
            content=self.__format_message(htmlPayload)
        )