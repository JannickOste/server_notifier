
import asyncio
import asyncio
import logging
import os
import sys

from app.core.services.manager import ServiceManager
from app.core.services.registry import ServiceRegistry
from app.core.config.environment import Environment
from app.monitor.monitor import Monitor



logger = logging.getLogger(Environment.service_name)

async def start():
    service_manager = ServiceManager()

    await service_manager.start_all_services()
    
async def main():    
    environment = Environment.load()
    logging.basicConfig(
        level=environment.log_level,
        format=f"%(asctime)s [{environment.service_name}] [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )
    
    ServiceRegistry.register_service("monitor", Monitor())
    
    logger.info("Starting services...")
    try:
        await start()
    except Exception:
        logger.exception("Failed to start services.")
        return



if __name__ == "__main__":
    asyncio.run(main())