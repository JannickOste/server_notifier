import asyncio
import logging
from typing import List
from app.core.module.base.module_base import ModuleBase
from app.core.messages.message_store import MessageStore
from app.messaging.discovery.message_dispatcher_discovery import MessageDispatcherDiscovery
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase

class MessagingModule(ModuleBase):
    
    thread = None
    logger = logging.getLogger(__name__)
    dispatchers: List[MessageDispatcherBase] = []
    
    def __init__(self):
        self.name = "Messaging"
    
    async def __initialize(self):
        dispatcher_classes = MessageDispatcherDiscovery.fetch_all()
        for dispatch_class in dispatcher_classes:
            try:
                dispatcher: MessageDispatcherBase = dispatch_class()
                await dispatcher.initialize()
                
                self.dispatchers.append(dispatcher)
            except Exception as e:
                self.logger.error("Failed to load dispatcher %s: %s", dispatch_class.__name__, e)
        
    async def __dispatch_loop(self):
        while True: 
            message = MessageStore.dequeue()
            if message:
                for dispatcher in self.dispatchers:
                    if message.type and message.type != dispatcher.type: 
                        continue
                    
                    try:
                        await dispatcher.dispatch(message)
                    except Exception as e:
                        self.logger.error("An error occured when attempting to dispatch message: %s", e)
                
            await asyncio.sleep(5)

    async def start(self):
        await self.__initialize()
        if not self.dispatchers:
            raise ValueError("No message dispatchers found")
        
        self.thread = asyncio.create_task(
            self.__dispatch_loop()
        )
    
    async def stop(self):
        if self.thread:
            self.thread.cancel()