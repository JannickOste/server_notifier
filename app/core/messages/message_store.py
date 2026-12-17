
from typing import List, Optional

from app.core.messages.message import Message


class MessageStore:
    messages: List[Message] = []
    
    @staticmethod
    def queue(message: Message):
        MessageStore.messages.append(message)
        
    @staticmethod
    def dequeue() -> Optional[Message]:
        return MessageStore.messages.pop()