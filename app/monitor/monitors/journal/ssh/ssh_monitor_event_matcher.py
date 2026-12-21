import re
from typing import Any, ClassVar, Dict, Optional, Tuple

from app.monitor.monitors.journal.ssh.ssh_monitor_event import SSH_MONITOR_EVENT


class SSHMonitorEventMatcher:

    patterns: ClassVar[Dict[SSH_MONITOR_EVENT, re.Pattern]] = {
        SSH_MONITOR_EVENT.connection_accepted: re.compile(
            r"Accepted (?P<method>\S+) for "
            r"(?P<username>\S+) from "
            r"(?P<ip>[0-9a-fA-F:.]+) "
            r"port (?P<port>\d+)"
            r"(?: (?P<protocol>ssh\d+))?"
            r"(?:: (?P<key_type>\S+) (?P<fingerprint>\S+))?"
        ),

        SSH_MONITOR_EVENT.connection_closed: re.compile(
            r"Connection closed by "
            r"(?:(?:authenticating|invalid) user )?"
            r"(?P<username>\S+) "
            r"(?P<ip>[0-9a-fA-F:.]+) "
            r"port (?P<port>\d+)"
            r"(?: \[(?P<state>[^\]]+)\])?"
        ),

        SSH_MONITOR_EVENT.connection_disconnected: re.compile(
            r"Received disconnect from "
            r"(?P<ip>[0-9a-fA-F:.]+) "
            r"port (?P<port>\d+):"
            r"(?P<reason_code>\d+): "
            r"(?P<reason>.*)"
        )
    }

    @classmethod
    def match(cls, message: str) -> Optional[Tuple[SSH_MONITOR_EVENT, Dict[str, Any]]]:
        for event, pattern in cls.patterns.items():
            match = pattern.search(message)

            if match:
                return event, match.groupdict()

        return None