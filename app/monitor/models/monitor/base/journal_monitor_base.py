import asyncio
import json
import logging
from abc import abstractmethod

from app.monitor.models.monitor.base.monitor_base import MonitorBase


class JournalMonitorBase(MonitorBase):

    logger = logging.getLogger(__name__)

    def __init__(self, journal_target: str):
        super().__init__()
        self._journal_target = journal_target

    async def monitor(self) -> None:
        command = [
            "journalctl",
            "--follow",
            "--no-pager",
            "--output=json",
            "-n", "0",
            "-t", self._journal_target,
        ]

        self.logger.info(
            "Starting journal reader for: %s",
            self._journal_target,
        )

        while True:
            proc = None

            try:
                proc = await asyncio.create_subprocess_exec(
                    *command,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL,
                )

                if proc.stdout is None:
                    self.logger.error("journalctl stdout pipe is unavailable")
                    break

                async for line in proc.stdout:
                    try:
                        entry = json.loads(line)
                        message = entry.get("MESSAGE", "")

                        if isinstance(message, list):
                            message = "".join(str(item) for item in message)

                        await self._on_event("message", {
                            "message": message,
                        })

                    except json.JSONDecodeError:
                        self.logger.warning("Invalid journal JSON")

                    except Exception:
                        self.logger.exception(
                            "Could not process journal data"
                        )

                self.logger.warning("journalctl exited; restarting")

            except asyncio.CancelledError:
                self.logger.info("Journal reader stopped")

                if proc is not None and proc.returncode is None:
                    proc.terminate()
                    await proc.wait()

                raise

            except Exception:
                self.logger.exception("Journal reader failed")

            finally:
                if proc is not None and proc.returncode is None:
                    proc.terminate()
                    await proc.wait()

            await asyncio.sleep(5)

    @abstractmethod
    async def _on_event(self, type, eventData) -> None:
        raise NotImplementedError