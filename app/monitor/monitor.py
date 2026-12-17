
import asyncio
import logging
from typing import List, Type

from app.core.services.base import ServiceBase
from app.monitor.discovery.monitor_discovery import MonitorDiscovery
from app.monitor.models.monitor.base.monitor_base import MonitorBase

class Monitor(ServiceBase):

    logger = logging.getLogger(__name__)
    monitor_tasks: List[asyncio.Task] = []

    def __init__(self):
        super().__init__("monitor")
        
    async def __fetch_available_monitors(self) -> List[MonitorBase]:
        monitor_classes: List[Type[MonitorBase]] = await MonitorDiscovery.fetch_monitors()
        self.logger.info(
            "Discovered %d monitors.",
            len(monitor_classes)
        )
        
        available_monitors: List[MonitorBase] = []
        for monitor_class in monitor_classes:
            monitor = monitor_class()
            if not await monitor.available():
                self.logger.warning(
                    "Monitor %s is not available and will be skipped.",
                    monitor.__class__.__name__
                )
                continue
            
            available_monitors.append(monitor)
            
        return available_monitors

    async def start(self):
        self.logger.info("Starting monitor service")
        monitors = await self.__fetch_available_monitors()

        for monitor in monitors:
            try:
                self.logger.info(
                    "Starting monitor: %s",
                    monitor.__class__.__name__
                )
                task = asyncio.create_task(monitor.monitor())
                
                self.monitor_tasks.append(task)
                
            except Exception as e:
                self.logger.error(
                    "Error occurred while creating monitor task for %s: %s",
                    monitor.__class__.__name__,
                    str(e)
                )


    async def stop(self):
        self.logger.info("Stopping monitor service")

        # Stop monitors here
        for task in self.monitor_tasks:
            task.cancel()
