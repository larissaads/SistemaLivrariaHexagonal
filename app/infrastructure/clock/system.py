from datetime import date

from app.domain.ports.clock import Clock


class SystemClock(Clock):
    """Data real, no fuso horário da máquina (ou do container)."""

    def today(self) -> date:
        return date.today()
