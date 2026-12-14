from types import TracebackType

from sqlalchemy.orm import Session, scoped_session

from app.domain.ports.unit_of_work import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session: scoped_session[Session]) -> None:
        self._session = session

    def __enter__(self) -> None:
        """Nada a fazer: o SQLAlchemy abre a transação no primeiro comando."""

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        try:
            if exc_type is None:
                self._session.commit()
        finally:
            # Fecha a sessão; o que não passou pelo commit é desfeito.
            self._session.remove()
