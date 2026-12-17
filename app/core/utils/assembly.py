
from dataclasses import dataclass
import importlib
import inspect
import pkgutil
from types import ModuleType
from typing import List, Optional, Type


@dataclass(frozen=True)
class AssemblyLoadOptions:
    subclass: Optional[Type] = None


class Assembly:
    @staticmethod
    def load(
        assembly: ModuleType,
        options: Optional[AssemblyLoadOptions] = None
    ) -> List[Type]:

        items: List[Type] = []
        target_base_class = options.subclass if options else None

        for module_info in pkgutil.walk_packages(
            assembly.__path__,
            prefix=f"{assembly.__name__}.",
        ):
            module = importlib.import_module(module_info.name)

            for _, obj in inspect.getmembers(module, inspect.isclass):

                if obj.__module__ != module.__name__:
                    continue

                if target_base_class is not None:
                    if obj is target_base_class or not issubclass(obj, target_base_class):
                        continue

                items.append(obj)

        return items
