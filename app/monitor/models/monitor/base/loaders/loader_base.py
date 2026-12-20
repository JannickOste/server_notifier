
from abc import abstractmethod, ABC
from typing import List, Type
from app.monitor.models.monitor.base.monitor_base import MonitorBase

class LoaderBase(ABC):
    @abstractmethod
    async def load(self) -> List[Type[MonitorBase]]:
        raise NotImplementedError("Subclasses must implement the load method.")
    