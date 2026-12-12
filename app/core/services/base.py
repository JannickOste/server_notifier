
from abc import abstractmethod

from app.core.services.registry import ServiceRegistry


class ServiceBase:
    def __init__(self, name):
        self.name = name
        
        ServiceRegistry.register_service(name, self)

    @abstractmethod
    async def start(self):
        raise NotImplementedError("Subclasses must implement the start method.")
    
    @abstractmethod
    async def stop(self):
        raise NotImplementedError("Subclasses must implement the stop method.")