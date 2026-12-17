import pkgutil
import importlib
import inspect
from typing import List, Type
import app.messaging.models.dispatchers as message_dispatcher_assembly
from app.messaging.models.base.message_dispatcher_base import MessageDispatcherBase
from app.core.utils.assembly import Assembly, AssemblyLoadOptions

class MessageDispatcherDiscovery:
    @staticmethod
    def fetch_all() -> List[Type[MessageDispatcherBase]]: 
        return Assembly.load(
                assembly=message_dispatcher_assembly, 
                options=AssemblyLoadOptions(
                    subclass=MessageDispatcherBase
                )
            )