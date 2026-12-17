
import importlib
import inspect
import pkgutil

from typing import List, Type

import app.monitor.loaders as loader_assembly
from app.monitor.models.monitor.base.loaders.loader_base import LoaderBase


class MonitorDiscovery:
    @staticmethod
    def fetch_loaders() -> List[Type[LoaderBase]]:
        loaders = []

        for module_info in pkgutil.walk_packages(
            loader_assembly.__path__,
            prefix=f"{loader_assembly.__name__}."
        ):
            module = importlib.import_module(module_info.name)

            for _, obj in inspect.getmembers(module, inspect.isclass):
                if (
                    issubclass(obj, LoaderBase)
                    and obj is not LoaderBase
                    and obj.__module__ == module.__name__
                ):
                    loaders.append(obj)

        return loaders

    @classmethod
    async def fetch_monitors(cls):
        monitors = []

        for loader_class in cls.fetch_loaders():
            loader = loader_class()
            loaded_monitors = await loader.load()
            monitors.extend(loaded_monitors)

        return monitors
