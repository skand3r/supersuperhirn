from abc import ABC, abstractmethod


class IHTTPClient(ABC):
    @abstractmethod
    def sende_anfrage(self, move: 'Move') -> str:
        pass

    @abstractmethod
    def empfange_antwort(self, response: str) -> 'Move':
        pass
