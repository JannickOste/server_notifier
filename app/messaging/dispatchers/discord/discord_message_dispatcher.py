from typing import Optional
import re
from html import unescape

from app.core.config.environment import Environment
from app.api.discord.discord_api import DiscordAPI
from app.api.discord.discord_credentials import DiscordCredentials
from app.core.messages.message import Message
from app.messaging.formatters.discord.discord_message_formatter import DiscordMessageFormatter
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase
from app.messaging.models.base.message_formatter_base import MessageFormatterBase




class DiscordMessageDispatcher(MessageDispatcherBase):
    type = "chat"
    __credentials: Optional[DiscordCredentials] = None
    __initialized: bool = False
    __message_formatter: MessageFormatterBase = DiscordMessageFormatter()
    
    async def initialize(self) -> None:
        env = Environment.load()
        
        if not env.discord_bot_token:
            raise ValueError("No discord bot token found")
        
        if not env.discord_channel_id:
            raise ValueError("No discord channel found")
        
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
    
    async def dispatch(self, message: Message) -> None:
        if not self.__initialized:
            raise RuntimeError(f"Instance not initialized, run: initialize() before function")
        
        if not self.__credentials:
            raise ValueError("No credentials found for discord")
        
        await DiscordAPI.send_message(
            token=self.__credentials.token, 
            channel_id=self.__credentials.channel, 
            content=self.__message_formatter.format(message.html)
        )