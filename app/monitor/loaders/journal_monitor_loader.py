from typing import List, Type

from app.core.utils.assembly import Assembly, AssemblyLoadOptions
from app.monitor.models.monitor.base.loaders.loader_base import LoaderBase
import app.monitor.monitors.journal as journal_monitor_models
from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase
from app.monitor.models.monitor.base.monitor_base import MonitorBase

class JournalMonitorLoader(LoaderBase):
    async def load(self) -> List[Type[MonitorBase]]:
        return  Assembly.load(
                    assembly=journal_monitor_models,
                    options=AssemblyLoadOptions(
                        subclass=JournalMonitorBase
                    )
                )