
import logging
from typing import List, Tuple

from app.core.services.base import ServiceBase
from app.core.services.registry import ServiceRegistry


logger = logging.getLogger(__name__)


class ServiceManager:
    def __init__(self) -> None:
        self._started_services: List[Tuple[str, ServiceBase]] = []
    
    async def start_all_services(self) -> None:
        services = ServiceRegistry.get_all_services()

        if not services:
            logger.warning("No services registered.")
            return

        logger.info("Starting %d services...", len(services))

        for name, service in services.items():
            if any(started_name == name for started_name, _ in self._started_services):
                logger.debug("Service '%s' is already running.", name)
                continue

            try:
                logger.info("Starting service '%s'.", name)
                await service.start()
                self._started_services.append((name, service))
                logger.info("Service '%s' started successfully.", name)

            except Exception:
                logger.exception("Failed to start service '%s'.", name)

        logger.info(
            "Started %d/%d services.",
            len(self._started_services),
            len(services),
        )

    async def stop_all_services(self) -> None:
        if not self._started_services:
            logger.debug("No services to stop.")
            return

        logger.info("Stopping %d services...", len(self._started_services))

        for name, service in self._started_services:
            try:
                await service.stop()
                logger.info("Service '%s' stopped successfully.", name)

            except Exception:
                logger.exception("Failed to stop service '%s'.", name)

        self._started_services.clear()
        logger.info("Service shutdown completed.")
