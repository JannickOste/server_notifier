

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.ssh_connection_closed_message import SSHConnectionClosedMessage
from app.monitor.monitors.journal.ssh.base.ssh_monitor_event_base import SSHMonitorEventBase
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSH_MONITOR_EVENT




class SSHConnectionClosedEvent(SSHMonitorEventBase):
    name = SSH_MONITOR_EVENT.connection_closed.value
    
    @dataclass(frozen=True)
    class SSHConnectionClosedEventParams:
        username: str; 
        ip: str; 
        port: str; 
        state: Optional[str]
        
    __logger = logging.getLogger(__name__)
    
    async def invoke(
        self, 
        data: MonitorBaseEventDataType
    ):

        params = self.SSHConnectionClosedEventParams(**data)
        self.__logger.info(f"SSH connection closed for user '{params.username}' from '{params.ip}:{params.port}'")
        
        messageObj = SSHConnectionClosedMessage;
        messageObj.message_type = self.name;
        
        MessageStore.queue(
            messageObj.create(
                hostname=System.hostname(),
                user=params.username,
                source=params.ip,
                port=params.port
            )
        )