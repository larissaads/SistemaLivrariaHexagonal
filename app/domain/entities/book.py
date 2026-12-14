from dataclasses import dataclass
from uuid import uuid4

from app.domain.exceptions.book import (
    BookUnavailableError,
    CopiesBelowLentError,
    InvalidBookDataError,
)


@dataclass
class Book:
    id: str
    title: str
    author: str
    isbn: str
    total_copies: int
    available_copies: int

    @classmethod
    def create(cls, title: str, author: str, isbn: str, total_copies: int) -> "Book":
        """Cadastra um livro novo: todas as cópias começam disponíveis."""
        cls._ensure_not_negative(total_copies)
        return cls(
            id=str(uuid4()),
            title=title,
            author=author,
            isbn=isbn,
            total_copies=total_copies,
            available_copies=total_copies,
        )

    @property
    def lent_copies(self) -> int:
        return self.total_copies - self.available_copies

    def lend(self) -> None:
        """Regras 1 e 6: só empresta se houver cópia, e baixa a quantidade."""
        if self.available_copies <= 0:
            raise BookUnavailableError(self.title)
        self.available_copies -= 1

    def give_back(self) -> None:
        """Regra 6: a cópia devolvida volta a ficar disponível."""
        self.available_copies += 1

    def change_total_copies(self, total_copies: int) -> None:
        """Muda o acervo sem perder de vista as cópias que estão emprestadas."""
        self._ensure_not_negative(total_copies)
        lent = self.lent_copies
        if total_copies < lent:
            raise CopiesBelowLentError(total_copies, lent)
        self.total_copies = total_copies
        self.available_copies = total_copies - lent

    @staticmethod
    def _ensure_not_negative(total_copies: int) -> None:
        if total_copies < 0:
            raise InvalidBookDataError("A quantidade de cópias não pode ser negativa")
