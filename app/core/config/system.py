from dataclasses import dataclass
from socket import gethostname
from sys import platform
from typing import Any

@dataclass(frozen=True)
class System:
    def __init__(self, name: str) -> None:
        raise RuntimeError("System instance not allowed")
    
    @staticmethod
    def hostname(): 
        return gethostname()
    
    @staticmethod
    def is_linux() -> bool:
        return platform.startswith("linux")