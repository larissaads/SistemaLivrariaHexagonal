from abc import ABC, abstractmethod

from app.domain.entities.book import Book


class BookUseCases(ABC):
    """Porta de entrada: o que o mundo externo pode pedir sobre livros."""

    @abstractmethod
    def register_book(self, title: str, author: str, isbn: str, total_copies: int) -> Book: ...

    @abstractmethod
    def list_books(self) -> list[Book]: ...

    @abstractmethod
    def get_book(self, book_id: str) -> Book: ...

    @abstractmethod
    def update_total_copies(self, book_id: str, total_copies: int) -> Book: ...
