import asyncio
from dataclasses import dataclass
import html
import re
from typing import Any, List, Optional, Pattern, Tuple

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.core.messages.message import Message
from app.core.utils.assembly import Assembly, AssemblyLoadOptions
from app.monitor.models.monitor.base.monitor_base import (
    MonitorBaseEventCallback,
    MonitorBaseEventDataType,
)
from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase
from .ssh_monitor_event import SSHMonitorEvent
import app.monitor.monitors.journal.ssh.events as ssh_monitor_event_assembly

class SSHMonitor(JournalMonitorBase):
    __event_parsers = []
    def __init__(self) -> None:
        super().__init__("sshd", "syslog")
        event_types = Assembly.load(
            assembly=ssh_monitor_event_assembly,
            options=AssemblyLoadOptions(
                subclass=SSHMonitorEvent
            )
        )
        
        for event_type in event_types:
            try:
                instance: SSHMonitorEvent = event_type.__call__()
                
                self._register_event(instance.name, instance.invoke)
                self.__event_parsers.append(instance)
            except Exception as e :
                self._logger.error(f"Failed to register event '%s': %s", event_type.__name__, e)
            
    
    async def available(self) -> bool:
        process = await asyncio.create_subprocess_exec(
            "systemctl",
            "show",
            "ssh.service",
            "--property=LoadState",
            "--value",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, _ = await process.communicate()
        return stdout.decode().strip() == "loaded"

    async def _on_message_event(
        self,
        event_data: MonitorBaseEventDataType,
    ) -> None:

        message: Optional[str] = event_data.get("message")

        if not isinstance(message, str):
            return
        
        for parser in self.__event_parsers:
            if parser.isEventMessage(message):
                await self._on_event(
                    parser.name,
                    {"message": message}
                )
