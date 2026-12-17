from typing import List, Type

from app.monitor.models.monitor.base.loaders.loader_base import LoaderBase
import app.monitor.models.monitor.journal as journal_monitor_models
from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase
from app.monitor.models.monitor.base.monitor_base import MonitorBase
import pkgutil
import importlib

class JournalMonitorLoader(LoaderBase):
    async def load(self) -> List[Type[MonitorBase]]:
        monitors = []
        for module_info in pkgutil.walk_packages(
            journal_monitor_models.__path__,
            prefix=f"{journal_monitor_models.__name__}."
        ):
            module = importlib.import_module(module_info.name)
            for _, obj in module.__dict__.items():
                if isinstance(obj, type) and issubclass(obj, JournalMonitorBase) and obj is not JournalMonitorBase:
                    monitors.append(obj)
                    
        return monitors