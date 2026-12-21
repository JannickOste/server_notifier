

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional, TypeAlias

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.connection_closed_message import SSHConnectionClosedMessage
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSHMonitorEvent


class SSHConnectionClosedEvent(SSHMonitorEvent):
    name = "ssh.connection.closed"  
    pattern = re.compile(
                r"Connection closed by "
                r"(?:(?:authenticating|invalid) user )?"
                r"(?P<username>\S+) "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+)"
                r"(?: \[(?P<state>[^\]]+)\])?"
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
            self.__logger.warning(f"SSH connection closed called with invalid message data, ignoring message...")
            return 
        
        params = match.groupdict()
        self.__logger.info(f"SSH connection closed for user '{params.get('username')}' from '{params.get('ip')}:{params.get('port')}'")
        
        MessageStore.queue(
            SSHConnectionClosedMessage.create(
                hostname=System.hostname(),
                user=params.get("username"),
                source=params.get("ip"),
                port=params.get("port")
            )
        )