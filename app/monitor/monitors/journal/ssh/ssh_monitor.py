import asyncio
from dataclasses import dataclass
from app.core.utils.assembly import Assembly, AssemblyLoadOptions
from app.monitor.models.monitor.base.monitor_base import (
    MonitorBaseEventDataType
)
from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase
from app.monitor.monitors.journal.ssh.ssh_monitor_event_matcher import SSHMonitorEventMatcher
from .base.ssh_monitor_event_base import SSHMonitorEventBase
import app.monitor.monitors.journal.ssh.events as ssh_monitor_event_assembly

class SSHMonitor(JournalMonitorBase):
    def __init__(self) -> None:
        super().__init__("sshd", "syslog")
        event_types = Assembly.load(
            assembly=ssh_monitor_event_assembly,
            options=AssemblyLoadOptions(
                subclass=SSHMonitorEventBase
            )
        )
        
        for event_type in event_types:
            try:
                instance: SSHMonitorEventBase = event_type.__call__()
                
                self._register_event(instance.name, instance.invoke)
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

        message = event_data.get("message")

        if not isinstance(message, str):
            return

        result = SSHMonitorEventMatcher.match(message)
        if result is None:
            return

        event, params = result
        self._logger.debug("'%s' invoking event '%s'", self.__class__.__name__, event.value)
        await self._on_event(
            event_type=event.value,
            event_data=params
        )