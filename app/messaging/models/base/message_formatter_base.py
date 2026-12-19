
from abc import abstractmethod


class MessageFormatterBase: 
    @abstractmethod
    def format(self, message: str) -> str:
        raise NotImplementedError("Subclasses must implement the format method.")