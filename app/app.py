
import asyncio
import logging
import sys

from app.core.managers.module_manager import ModuleManager
from app.core.services.registry import ModuleRegistry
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

    ModuleRegistry.register("monitoring", Monitor())
    ModuleRegistry.register("messaging", MessagingService())

    service_manager = ModuleManager()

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
