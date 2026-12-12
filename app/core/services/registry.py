
from typing import Optional, Dict 


from app.core.services.base import ServiceBase


class ServiceRegistry:
    services: Dict[str, ServiceBase] = {}
    
    @staticmethod
    def register_service(name, service: ServiceBase):
        ServiceRegistry.services[name] = service

    @staticmethod
    def get_service(name: str) -> Optional[ServiceBase]:
        return ServiceRegistry.services.get(name)  

    @staticmethod
    def get_all_services() -> Dict[str, ServiceBase]:
        return { **ServiceRegistry.services }