
import asyncio
import re
import html
from typing import Any, Dict

from app.core.messages.message_store import MessageStore
from app.core.messages.message import Message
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
        MessageStore.queue(Message(
            message_type="ssh.connection.accepted", 
            html=(
                "🟢 <b>SSH Connection Established</b>\n"
                f"Method: <code>{html.escape(method)}</code>\n"
                f"Source: <code>{html.escape(ip)}:"
                f"{html.escape(port)}</code>"
            )))
                        

    async def __connection_closed_event(
        self,
        username: str,
        ip: str,
        port: str,
        state: str = None,
    ):
        MessageStore.queue(Message(
            message_type="ssh.connection.closed", 
            html=(
                "🔴 <b>SSH Connection closed</b>\n"
                f"User: <code>{html.escape(username)}</code>\n"
                f"Source: <code>{html.escape(ip)}</code>"
            )))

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
        MessageStore.queue(Message(
            message_type="ssh.connection.disconnected", 
            html=(
                "🟡 <b>SSH Connection disconnected</b>\n"
                f"IP: <code>{html.escape(ip)}</code>\n"
                f"Reason: <code>{html.escape(reason)}</code>"
            )))
        