

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional, TypeAlias

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.ssh_connection_disconnected_message import SSHConnectionDisconnectedMessage
from app.monitor.monitors.journal.ssh.messages.ssh_connection_accepted_message import SSHConnectionMessage
from app.monitor.monitors.journal.ssh.base.ssh_monitor_event_base import SSHMonitorEventBase
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSH_MONITOR_EVENT


class SSHConnectionDisconnectedEvent(SSHMonitorEventBase):
    name = SSH_MONITOR_EVENT.connection_disconnected.value
    
    @dataclass(frozen=True)
    class SSHConnectionDisconnectEventParams:
        hostname: str; 
        ip: str
        reason: str 
            
    __logger = logging.getLogger(__name__)
    
    async def invoke(
        self, 
        data: MonitorBaseEventDataType
    ):
        params = self.SSHConnectionDisconnectEventParams(**data)
        self.__logger.info(f"SSH connection disconnected from '{params.ip}'")
        
        MessageStore.queue(
            SSHConnectionDisconnectedMessage.create(
                hostname=System.hostname(),
                source=params.ip,
                reason=params.reason
            )
        )
