
from abc import ABC, abstractmethod


class MessageFormatterBase(ABC): 
    @abstractmethod
    def format(self, message: str) -> str:
        raise NotImplementedError("Subclasses must implement the format method.")