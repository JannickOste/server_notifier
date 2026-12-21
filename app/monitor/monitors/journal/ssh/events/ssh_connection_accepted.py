

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional, TypeAlias

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.ssh_connection_accepted_message import SSHConnectionMessage
from app.monitor.monitors.journal.ssh.base.ssh_monitor_event_base import SSHMonitorEventBase
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSH_MONITOR_EVENT


class SSHConnectionAcceptedEvent(SSHMonitorEventBase):
    name = SSH_MONITOR_EVENT.connection_accepted.value;
    __logger = logging.getLogger(__name__)
    
    @dataclass(frozen=True)
    class SSHConnectionAcceptedEventParams:
        method: str
        username: str 
        ip: str 
        port: str
        protocol: Optional[str]
        key_type: Optional[str]
        fingerprint: Optional[str]
    
    async def invoke(
        self, 
        data: MonitorBaseEventDataType
    ):
        params = self.SSHConnectionAcceptedEventParams(**data)
        self.__logger.info(f"SSH Connection accepted for user '{params.method}' from '{params.ip}:{params.port}'")
        
        MessageStore.queue(
            SSHConnectionMessage.create(
                hostname=System.hostname(),
                method=params.method,
                source=params.ip,
                port=params.port
            )
        );
        