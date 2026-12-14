from abc import ABC, abstractmethod
from datetime import date


class Clock(ABC):
    """Porta de saída: de onde o núcleo tira a data de hoje."""

    @abstractmethod
    def today(self) -> date: ...
