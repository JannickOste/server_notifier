from typing import List, Optional

from app.core.messages.message import Message


class MessageStore:
    messages: List[Message] = []

    @staticmethod
    def queue(message: Message) -> None:
        MessageStore.messages.append(message)

    @staticmethod
    def dequeue() -> Optional[Message]:
        if not MessageStore.messages:
            return None

        return MessageStore.messages.pop(0)