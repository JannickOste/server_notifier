
from typing import Optional, Dict

from app.core.module.base.module_base import ModuleBase 



class ModuleRegistry:
    services: Dict[str, ModuleBase] = {}
    
    @staticmethod
    def register(name, service: ModuleBase):
        ModuleRegistry.services[name] = service

    @staticmethod
    def get(name: str) -> Optional[ModuleBase]:
        return ModuleRegistry.services.get(name)  

    @staticmethod
    def get_all() -> Dict[str, ModuleBase]:
        return { **ModuleRegistry.services }