from typing import Any, Dict
from abc import abstractmethod, ABC

class MonitorBase(ABC):
    @abstractmethod
    async def _on_event(self, type: str, eventData: Dict[str, Any]) -> None:
        raise NotImplementedError("Subclasses must implement the _on_event method.")

    @abstractmethod
    async def monitor(self) -> None:
        raise NotImplementedError("Subclasses must implement the monitor method.")

    @abstractmethod
    async def available(self) -> bool:
        raise NotImplementedError("Subclasses must implement the available method.")