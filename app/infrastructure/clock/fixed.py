from datetime import date, timedelta

from app.domain.ports.clock import Clock


class FixedClock(Clock):
    """Data controlada pelo teste: só anda quando `advance` é chamado."""

    def __init__(self, today: date) -> None:
        self._today = today

    def today(self) -> date:
        return self._today

    def advance(self, days: int) -> None:
        self._today += timedelta(days=days)
