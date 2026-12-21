from abc import ABC, abstractmethod
from re import Pattern
from typing import Any, ClassVar, Dict, TypeAlias, Union,  Awaitable, Callable

from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType

class SSHMonitorEvent(ABC):
    pattern: Pattern[str];
    name: str
    
    def isEventMessage(self, message: str) -> bool:
        return self.pattern.search(message) is not None
            
    @abstractmethod 
    async def invoke(self, data: MonitorBaseEventDataType) -> None:
        raise NotImplementedError()