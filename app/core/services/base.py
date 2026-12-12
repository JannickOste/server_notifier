
from abc import abstractmethod



class ServiceBase:
    def __init__(self, name):
        self.name = name

    @abstractmethod
    async def start(self):
        raise NotImplementedError("Subclasses must implement the start method.")
    
    @abstractmethod
    async def stop(self):
        raise NotImplementedError("Subclasses must implement the stop method.")