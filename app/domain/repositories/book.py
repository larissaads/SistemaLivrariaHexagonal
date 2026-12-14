from abc import ABC, abstractmethod

from app.domain.entities.book import Book


class BookRepository(ABC):
    """Porta de saída: o que o núcleo precisa para guardar e recuperar livros."""

    @abstractmethod
    def add(self, book: Book) -> None: ...

    @abstractmethod
    def update(self, book: Book) -> None: ...

    @abstractmethod
    def get_by_id(self, book_id: str) -> Book | None: ...

    @abstractmethod
    def get_by_isbn(self, isbn: str) -> Book | None: ...

    @abstractmethod
    def list_all(self) -> list[Book]:
        """Todos os livros, em ordem de título."""
