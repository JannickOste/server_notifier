
from abc import ABC, abstractmethod
import asyncio
import json
import logging
import subprocess
from typing import Any, Awaitable, Callable, Dict, List, Literal, Optional, Union

from app.monitor.models.monitor.base.monitor_base import MonitorBase

ReaderType = Literal["syslog", "systemd"]
EventCallback = Callable[..., Awaitable[None]]

JourmalMonitorBaseEventType = Union[Literal["message"], str]
JourmalMonitorBaseEventDataType = Dict[str, Any]

class JournalMonitorBase(MonitorBase, ABC):
    _logger: logging.Logger = logging.getLogger(__name__)
    __process: Optional[asyncio.subprocess.Process] = None
    __event_handlers: Dict[str, List[EventCallback]] = {}
    
    def __init__(
        self,
        journal_target: str,
        reader_type: ReaderType,
    ) -> None:
        super().__init__()

        self._journal_target = journal_target
        self._reader_type = reader_type

        self._register_event("message", self._on_message_event)

    async def monitor(self) -> None:
        while True:
            try:
                await self.__start_reader()
                await self.__read_lines()

            except asyncio.CancelledError:
                self._logger.info(f"Journal reader ({self.__name__}) cancelled")
                raise

            except Exception:
                self._logger.exception(f"Journal reader ({self.__name__}) failed")

            finally:
                await self.__stop_reader()

            await asyncio.sleep(5)

    async def __start_reader(self) -> None:
        command = [
            "journalctl",
            "--follow",
            "--no-pager",
            "--output=json",
            "-n", "0",
            "-t" if self._reader_type == "syslog" else "-u",
            self._journal_target,
        ]

        self._logger.debug(
            "Starting journal reader: %s",
            self._journal_target,
        )

        self.__process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )

        self._logger.debug(
            "journalctl started (PID: %s)",
            self.__process.pid,
        )

    async def __read_lines(self) -> None:
        if self.__process is None or self.__process.stdout is None:
            raise RuntimeError("Journal reader is not running")

        while line := await self.__process.stdout.readline():
            await self.__process_entry(line)

        returncode = await self.__process.wait()

        self._logger.debug(
            "journalctl exited with code %s",
            returncode,
        )

    async def __process_entry(self, line: bytes) -> None:
        try:
            entry: Dict[str, Any] = json.loads(line)

            message = entry.get("MESSAGE", "")

            if isinstance(message, list):
                message = "".join(str(part) for part in message)

            await self._on_event(
                "message",
                {
                    "message": message,
                    "eventData": entry,
                },
            )

        except json.JSONDecodeError:
            self._logger.warning("Invalid journal JSON")

        except Exception:
            self._logger.exception("Event processing failed")

    async def __stop_reader(self) -> None:
        process = self.__process
        self.__process = None

        if process is None:
            return

        if process.returncode is None:
            process.terminate()

            try:
                await asyncio.wait_for(process.wait(), timeout=5)

            except asyncio.TimeoutError:
                process.kill()
                await process.wait()

    def _register_event(
        self,
        type: JourmalMonitorBaseEventType,
        callback: EventCallback,
    ) -> None:
        self.__event_handlers.setdefault(type, []).append(callback)

    async def _on_event(
        self,
        type: JourmalMonitorBaseEventType,
        eventData: JourmalMonitorBaseEventDataType,
    ) -> None:
        for callback in self.__event_handlers.get(type, []):
            await callback(**eventData)

    @abstractmethod
    async def _on_message_event(
        self,
        message: str,
        eventData: JourmalMonitorBaseEventDataType,
    ) -> None:
        pass
