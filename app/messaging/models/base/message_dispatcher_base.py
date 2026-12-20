
from abc import abstractmethod
from dataclasses import dataclass
from typing import ClassVar, Literal, TypeAlias

MessageDispatcherType: TypeAlias = Literal["mail", "chat", "webhook"]

@dataclass(frozen=True)
class MessageDispatcherBase:
    type: ClassVar[MessageDispatcherType]
    
    @abstractmethod
    async def initialize(self) -> None:
        raise NotImplementedError("Subclasses must implement the initialize method.")
    
    @abstractmethod
    async def dispatch(self, htmlPayload: str):
        raise NotImplementedError("Subclasses must implement the dispatch method.")