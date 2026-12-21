

from dataclasses import dataclass
import datetime
import logging
import re
from typing import Optional, TypeAlias

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.monitor.models.monitor.base.monitor_base import MonitorBaseEventDataType
from app.monitor.monitors.journal.ssh.messages.connection_message import SSHConnectionMessage
from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSHMonitorEvent


class SSHConnectionAcceptedEvent(SSHMonitorEvent):
    name = "ssh.connection.accepted"  
    pattern = re.compile(
                r"Accepted (?P<method>\S+) for "
                r"(?P<username>\S+) from "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+)"
                r"(?: (?P<protocol>ssh\d+))?"
                r"(?:: (?P<key_type>\S+) (?P<fingerprint>\S+))?"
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
            self.__logger.warning(f"SSH Connection accepted called with invalid message data, ignoring message...")
            return 
        
        params = match.groupdict()
        self.__logger.info(f"SSH Connection accepted for user '{params.get('username')}' from '{params.get('ip')}:{params.get('port')}'")
        
        MessageStore.queue(
            SSHConnectionMessage.create(
                hostname=System.hostname(),
                method=params.get("method", "unkown"),
                source=params.get("ip", "unkown"),
                port=params.get("port", "unkown")
            )
        );
        