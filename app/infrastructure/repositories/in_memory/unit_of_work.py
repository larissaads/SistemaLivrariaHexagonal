from types import TracebackType

from app.domain.ports.unit_of_work import UnitOfWork
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase


class InMemoryUnitOfWork(UnitOfWork):
    """Fotografa as "tabelas" na entrada e restaura a foto se der erro."""

    def __init__(self, database: InMemoryDatabase) -> None:
        self._database = database
        self._snapshot = InMemoryDatabase()

    def __enter__(self) -> None:
        self._snapshot = InMemoryDatabase(
            books=dict(self._database.books),
            members=dict(self._database.members),
            loans=dict(self._database.loans),
        )

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self._database.books = self._snapshot.books
            self._database.members = self._snapshot.members
            self._database.loans = self._snapshot.loans
