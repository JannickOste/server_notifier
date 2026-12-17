
import asyncio
import re
from typing import Any, Dict

from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase


class SSHMonitor(JournalMonitorBase):
    def __init__(self):
        super().__init__("sshd", "syslog")

        self._message_handlers = [
            (
                re.compile(
                    r"Accepted (?P<method>\S+) for "
                    r"(?P<username>\S+) from "
                    r"(?P<ip>[0-9a-fA-F:.]+) "
                    r"port (?P<port>\d+)"
                    r"(?: (?P<protocol>ssh\d+))?"
                    r"(?:: (?P<key_type>\S+) (?P<fingerprint>\S+))?"
                ),
                self.__connection_event,
            ),

            (
                re.compile(
                    r"Connection closed by "
                    r"(?:(?:authenticating|invalid) user )?"
                    r"(?P<username>\S+) "
                    r"(?P<ip>[0-9a-fA-F:.]+) "
                    r"port (?P<port>\d+)"
                    r"(?: \[(?P<state>[^\]]+)\])?"
                ),
                self.__connection_closed_event,
            ),

            (
                re.compile(
                    r"pam_unix\(sshd:session\): "
                    r"session closed for user (?P<username>\S+)"
                ),
                self.__session_closed_event,
            ),

            (
                re.compile(
                    r"Received disconnect from "
                    r"(?P<ip>[0-9a-fA-F:.]+) "
                    r"port (?P<port>\d+):"
                    r"(?P<reason_code>\d+): "
                    r"(?P<reason>.*)"
                ),
                self.__disconnect_event,
            ),
        ]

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

    async def _on_event(
        self,
        event_type: str,
        event_data: Dict[str, Any],
    ):
        if event_type == "message":
            await self.__on_message_event(
                event_data.get("message", "")
            )

    async def __on_message_event(self, message: str):
        self.logger.debug("SSH Message: %s", message)

        for pattern, handler in self._message_handlers:
            match = pattern.search(message)

            if match:
                await handler(**match.groupdict())
                return

    async def __connection_event(
        self,
        method: str,
        username: str,
        ip: str,
        port: str,
        protocol: str = None,
        key_type: str = None,
        fingerprint: str = None,
    ):
        self.logger.info(
            "SSH Connection Accepted: "
            "user=%s ip=%s port=%s method=%s "
            "protocol=%s key_type=%s fingerprint=%s",
            username,
            ip,
            port,
            method,
            protocol,
            key_type,
            fingerprint,
        )

    async def __connection_closed_event(
        self,
        username: str,
        ip: str,
        port: str,
        state: str = None,
    ):
        self.logger.info(
            "SSH Connection Closed: "
            "user=%s ip=%s port=%s state=%s",
            username,
            ip,
            port,
            state,
        )

    async def __session_closed_event(self, username: str):
        self.logger.info(
            "SSH Session Closed: user=%s",
            username,
        )

    async def __disconnect_event(
        self,
        ip: str,
        port: str,
        reason_code: str,
        reason: str,
    ):
        self.logger.info(
            "SSH Disconnected: "
            "ip=%s port=%s code=%s reason=%s",
            ip,
            port,
            reason_code,
            reason,
        )
