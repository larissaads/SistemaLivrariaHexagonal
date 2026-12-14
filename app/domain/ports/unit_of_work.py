from abc import ABC, abstractmethod
from types import TracebackType


class UnitOfWork(ABC):
    """Porta de saída: agrupa várias gravações em "tudo ou nada".

        with unit_of_work:
            books.update(book)
            loans.add(loan)

    Se o bloco termina normalmente, tudo é gravado. Se uma exceção escapa dele,
    nada é gravado e a exceção segue adiante.
    """

    @abstractmethod
    def __enter__(self) -> None: ...

    @abstractmethod
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...
