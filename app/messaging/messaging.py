import asyncio
import logging
from app.core.services.base import ServiceBase
from app.core.messages.message_store import MessageStore

class MessagingService(ServiceBase):
    
    thread = None
    logger = logging.getLogger(__name__)
    
    def __init__(self):
        self.name = "Messaging"
        
    async def __dispatch_loop(self):
        while True: 
            message = MessageStore.dequeue()
            if message:
                print(message)
                
            await asyncio.sleep(5)

    async def start(self):
        self.thread = asyncio.create_task(self.__dispatch_loop())
    
    async def stop(self):
        if self.thread:
            self.thread.cancel()