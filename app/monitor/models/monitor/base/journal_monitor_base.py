
import asyncio
import json
import logging
import subprocess
from typing import Any, Dict, Literal

from app.monitor.models.monitor.base.monitor_base import MonitorBase


class JournalMonitorBase(MonitorBase):
    logger = logging.getLogger(__name__)
    __reader_type: Literal["syslog", "systemd"] = "syslog"

    def __init__(self, journal_target: str, type: Literal["syslog", "systemd"]):
        super().__init__()
        self._journal_target = journal_target
        self._process = None
        self.__reader_type = type

    async def monitor(self) -> None:
        command = [
            "journalctl",
            "--follow",
            "--no-pager",
            "--output=json",
            "-n", "0",
            ("-t" if self.__reader_type == "syslog" else "-u"),
            self._journal_target,
        ]

        while True:
            try:
                self.logger.debug(
                    "Starting journal reader: %s",
                    self._journal_target,
                )

                self._process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    bufsize=1,
                )

                self.logger.debug(
                    "journalctl started (PID: %s)",
                    self._process.pid,
                )

                while True:
                    line = await asyncio.to_thread(
                        self._process.stdout.readline
                    )

                    if not line:
                        if self._process.poll() is not None:
                            break
                        continue

                    try:
                        entry = json.loads(line)

                        message = entry.get("MESSAGE", "")

                        if isinstance(message, list):
                            message = "".join(str(x) for x in message)

                        await self._on_event("message", {
                            "message": message,
                        })

                    except json.JSONDecodeError:
                        self.logger.warning("Invalid journal JSON")

                    except Exception:
                        self.logger.exception("Event processing failed")

                self.logger.debug(
                    "journalctl exited with code %s",
                    self._process.returncode,
                )

            except asyncio.CancelledError:
                self.logger.info("Journal reader cancelled")
                raise

            except Exception:
                self.logger.exception("Journal reader failed")

            finally:
                if self._process is not None:
                    if self._process.poll() is None:
                        self._process.terminate()

                    await asyncio.to_thread(self._process.wait)
                    self._process.stdout.close()
                    self._process = None

            await asyncio.sleep(5)

    async def _on_event(
        self,
        type: str,
        eventData: Dict[str, Any],
    ) -> None:
        raise NotImplementedError
