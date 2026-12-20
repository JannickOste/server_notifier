
from typing import Optional

from app.api.telegram.telegram_api import TelegramAPI
from app.api.telegram.telegram_credentials import TelegramCredentials
from app.core.config.environment import Environment
from app.core.messages.message import Message
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase


class TelegramMessageDispatcher(MessageDispatcherBase):
    type = "chat"
    
    __credentials: Optional[TelegramCredentials] = None
    __initialized: bool = False
    
    async def initialize(self) -> None:
        credentials = Environment.telegram
        if not credentials:
            raise EnvironmentError("Telegram credentials not found.")
        
        if not await TelegramAPI.get_current_bot(credentials.token):
            raise EnvironmentError("Invalid telegram token")
        
        if not await TelegramAPI.get_chat(credentials.token, credentials.channel):
            raise EnvironmentError("Invalid telegram channel id")
        
        self.__initialized = True
        self.__credentials = credentials
        
        
    
    async def dispatch(self, message: Message):
        if not self.__initialized:
            raise RuntimeError(f"Instance not initialized, run: initialize() before function")
        
        if not self.__credentials:
            raise ValueError("No credentials found for discord")
        
        await TelegramAPI.send_message(
            token=self.__credentials.token, 
            chat_id=self.__credentials.channel, 
            content=message.html
        )