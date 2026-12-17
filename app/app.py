
import asyncio
import logging
import sys

from app.core.services.manager import ServiceManager
from app.core.services.registry import ServiceRegistry
from app.core.config.environment import Environment
from app.monitor.monitor import Monitor
from app.messaging.messaging import MessagingService


logger = logging.getLogger(__name__)


async def main():
    environment = Environment.load()

    logging.basicConfig(
        level=environment.log_level,
        format=f"%(asctime)s [{environment.service_name}] [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    ServiceRegistry.register_service("monitoring", Monitor())
    ServiceRegistry.register_service("messaging", MessagingService())

    service_manager = ServiceManager()

    logger.info("Starting services...")

    try:
        await service_manager.start_all_services()

        # Keep the event loop alive while background services run.
        await asyncio.Event().wait()

    except asyncio.CancelledError:
        logger.info("Application shutting down")
        raise

    except Exception:
        logger.exception("Application failed")

    finally:
        logger.info("Application stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
