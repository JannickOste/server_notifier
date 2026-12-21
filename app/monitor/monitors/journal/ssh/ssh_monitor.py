import asyncio
from dataclasses import dataclass
import html
import re
from typing import Any, List, Optional, Pattern, Tuple

from app.core.config.system import System
from app.core.messages.message_store import MessageStore
from app.core.messages.message import Message
from app.monitor.models.monitor.base.monitor_base import (
    MonitorBaseEventCallback,
    MonitorBaseEventDataType,
)
from app.monitor.models.monitor.base.journal_monitor_base import JournalMonitorBase


@dataclass(frozen=True)
class SSHConnectionEventData:
    method: str
    username: str
    ip: str
    port: str
    protocol: Optional[str] = None
    key_type: Optional[str] = None
    fingerprint: Optional[str] = None


@dataclass(frozen=True)
class SSHDisconnectEventData:
    ip: str
    port: str
    reason_code: str
    reason: str


@dataclass(frozen=True)
class SSHConnectionClosedEventData:
    username: str
    ip: str
    port: str
    state: Optional[str] = None


@dataclass(frozen=True)
class SSHSessionClosedEventData:
    username: str


class SSHMonitor(JournalMonitorBase):

    def __init__(self) -> None:
        super().__init__("sshd", "syslog")

        self.__message_handlers: List[
            Tuple[Pattern[str], str]
        ] = []

        self.__register_message_handler(
            re.compile(
                r"Accepted (?P<method>\S+) for "
                r"(?P<username>\S+) from "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+)"
                r"(?: (?P<protocol>ssh\d+))?"
                r"(?:: (?P<key_type>\S+) (?P<fingerprint>\S+))?"
            ),
            "connect",
            self.__connection_event,
        )

        self.__register_message_handler(
            re.compile(
                r"Connection closed by "
                r"(?:(?:authenticating|invalid) user )?"
                r"(?P<username>\S+) "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+)"
                r"(?: \[(?P<state>[^\]]+)\])?"
            ),
            "connection_closed",
            self.__connection_closed_event,
        )

        self.__register_message_handler(
            re.compile(
                r"pam_unix\(sshd:session\): "
                r"session closed for user (?P<username>\S+)"
            ),
            "session_closed",
            self.__session_closed_event,
        )

        self.__register_message_handler(
            re.compile(
                r"Received disconnect from "
                r"(?P<ip>[0-9a-fA-F:.]+) "
                r"port (?P<port>\d+):"
                r"(?P<reason_code>\d+): "
                r"(?P<reason>.*)"
            ),
            "disconnect",
            self.__disconnect_event,
        )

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

        message: Optional[str] = event_data.get("message")

        if not isinstance(message, str):
            return

        for pattern, event_type in self.__message_handlers:
            match = pattern.search(message)

            if match:
                await self._on_event(
                    event_type,
                    match.groupdict(),
                )
                return

    def __register_message_handler(
        self,
        pattern: Pattern[str],
        event_type: str,
        callback: MonitorBaseEventCallback,
    ) -> None:
        self.__message_handlers.append((pattern, event_type))
        self._register_event(event_type, callback)

    async def __connection_event(
        self,
        data: MonitorBaseEventDataType,
    ) -> None:
        event = SSHConnectionEventData(**data)

        MessageStore.queue(
            Message(
                message_type="ssh.connection.accepted",
                html=(
                    "🟢 <b>SSH Connection Established</b>\n"
                    f"Hostname: <code>{html.escape(System.hostname())}</code>\n"
                    f"Method: <code>{html.escape(event.method)}</code>\n"
                    f"Source: <code>{html.escape(event.ip)}:"
                    f"{html.escape(event.port)}</code>"
                ),
            )
        )

    async def __connection_closed_event(
        self,
        data: MonitorBaseEventDataType,
    ) -> None:
        event = SSHConnectionClosedEventData(**data)

        MessageStore.queue(
            Message(
                message_type="ssh.connection.closed",
                html=(
                    "🔴 <b>SSH Connection closed</b>\n"
                    f"Hostname: <code>{html.escape(System.hostname())}</code>\n"
                    f"User: <code>{html.escape(event.username)}</code>\n"
                    f"Source: <code>{html.escape(event.ip)}:"
                    f"{html.escape(event.port)}</code>"
                ),
            )
        )

    async def __session_closed_event(
        self,
        data: MonitorBaseEventDataType,
    ) -> None:
        event = SSHSessionClosedEventData(**data)

        self._logger.info(
            "SSH Session Closed: user=%s",
            event.username,
        )

    async def __disconnect_event(
        self,
        data: MonitorBaseEventDataType,
    ) -> None:
        event = SSHDisconnectEventData(**data)

        MessageStore.queue(
            Message(
                message_type="ssh.connection.disconnected",
                html=(
                    "🟡 <b>SSH Connection disconnected</b>\n"
                    f"Hostname: <code>{html.escape(System.hostname())}</code>\n"
                    f"IP: <code>{html.escape(event.ip)}</code>\n"
                    f"Reason: <code>{html.escape(event.reason)}</code>"
                ),
            )
        )
