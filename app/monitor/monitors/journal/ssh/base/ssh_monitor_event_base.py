from abc import ABC, abstractmethod
import datetime

from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType

class SSHMonitorEventBase(ABC):
    name: str
    timestamp = datetime.date.today()
    
    @abstractmethod 
    async def invoke(self, data: MonitorBaseEventDataType) -> None:
        raise NotImplementedError()