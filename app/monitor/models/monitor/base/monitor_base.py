from abc import abstractmethod
import asyncio
from typing import Any, Dict

class MonitorBase:
    def _on_event(self, type: str, eventData: Dict[str, Any]):
        raise NotImplementedError("Subclasses must implement the _on_event method.")

    @abstractmethod
    async def monitor(self):
        raise NotImplementedError("Subclasses must implement the monitor method.")

    @abstractmethod
    async def available(self) -> bool:
        raise NotImplementedError("Subclasses must implement the available method.")