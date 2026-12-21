

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional, TypeAlias

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.connection_disconnected_message import SSHConnectionDisconnectedMessage
from app.monitor.monitors.journal.ssh.messages.connection_message import SSHConnectionMessage
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSHMonitorEvent


class SSHConnectionDisconnectedEvent(SSHMonitorEvent):
    name = "ssh.connection.disconnected"  
    pattern = re.compile(
                r"Received disconnect from "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+):"
                r"(?P<reason_code>\d+): "
                r"(?P<reason>.*)"
            )
    
    timestamp = datetime.date.today()
    __logger = logging.getLogger(__name__)
    
    async def invoke(
        self, 
        data: MonitorBaseEventDataType
    ):
        match = self.pattern.search(
            data.get("message", "")
        )
        
        if not match:
            self.__logger.warning(f"SSH connection disconnect called with invalid message data, ignoring message...")
            return 
        
        params = match.groupdict()
        self.__logger.info(f"SSH connection disconnected from '{params.get('ip')}:{params.get('port')}'")
        
        MessageStore.queue(
            SSHConnectionDisconnectedMessage.create(
                hostname=System.hostname(),
                source=params.get("ip"),
                reason=params.get('reason')
            )
        )
