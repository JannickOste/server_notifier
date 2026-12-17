
from abc import abstractmethod


class MessageDispatcherBase:
    @abstractmethod
    async def initialize(self) -> None:
        raise NotImplementedError("Subclasses must implement the initialize method.")
    
    @abstractmethod
    async def dispatch(self, htmlPayload: str):
        raise NotImplementedError("Subclasses must implement the dispatch method.")