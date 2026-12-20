from typing import List, Type

import app.monitor.loaders as loader_assembly
from app.core.utils.assembly import Assembly, AssemblyLoadOptions
from app.monitor.models.monitor.base.loaders.loader_base import LoaderBase
from app.monitor.models.monitor.base.monitor_base import MonitorBase


class MonitorDiscovery:
    @staticmethod
    async def fetch_loaders() -> List[Type[LoaderBase]]:
        return Assembly.load(
            assembly=loader_assembly,
            options=AssemblyLoadOptions(
                subclass=LoaderBase
            )
        )

    @classmethod
    async def fetch_monitors(cls) -> List[Type[MonitorBase]]:
        monitors: List[Type[MonitorBase]] = []
        
        for loader_class in await cls.fetch_loaders():
            loader = loader_class.__call__()
            loaded_monitors = await loader.load()
            
            monitors.extend(loaded_monitors)

        return monitors
