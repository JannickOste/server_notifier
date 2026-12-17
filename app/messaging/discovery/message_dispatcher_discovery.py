import pkgutil
import importlib
import inspect
from typing import List, Type
import app.messaging.models.dispatchers as message_dispatcher_assembly
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase

class MessageDispatcherDiscover:
    @staticmethod
    def fetch_items() -> List[Type[MessageDispatcherBase]]: 
        dispatchers = []
      
        for module_info in pkgutil.walk_packages(
            message_dispatcher_assembly.__path__,
            prefix=f"{message_dispatcher_assembly.__name__}."
        ):            
            module = importlib.import_module(module_info.name)

            for _, obj in inspect.getmembers(module, inspect.isclass):
                if (
                    issubclass(obj, MessageDispatcherBase)
                    and obj is not MessageDispatcherBase
                    and obj.__module__ == module.__name__
                ):
                    dispatchers.append(obj)
                    
        return dispatchers