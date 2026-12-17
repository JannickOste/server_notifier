
from abc import abstractmethod
from typing import List, Type
from app.monitor.models.monitor.base.monitor_base import MonitorBase

class LoaderBase:
    
    @abstractmethod
    async def load(self) -> List[Type[MonitorBase]]:
        raise NotImplementedError("Subclasses must implement the load method.")
    