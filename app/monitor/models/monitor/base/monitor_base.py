from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any, Dict, TypeAlias

MonitorBaseEventDataType: TypeAlias = Dict[str, Any]

MonitorBaseEventCallback: TypeAlias = Callable[
    [MonitorBaseEventDataType],
    Awaitable[None],
]


class MonitorBase(ABC):

    def __init__(self) -> None:
        self.__event_handlers: dict[
            str, list[MonitorBaseEventCallback]
        ] = {}

    async def _on_event(
        self,
        event_type: str,
        event_data: MonitorBaseEventDataType,
    ) -> None:
        for callback in self.__event_handlers.get(event_type, []):
            await callback(event_data)

    def _register_event(
        self,
        event_type: str,
        callback: MonitorBaseEventCallback,
    ) -> None:
        self.__event_handlers.setdefault(event_type, []).append(callback)

    @abstractmethod
    async def monitor(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def available(self) -> bool:
        raise NotImplementedError
