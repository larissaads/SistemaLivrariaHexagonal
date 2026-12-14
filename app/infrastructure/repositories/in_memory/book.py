from dataclasses import replace

from app.domain.entities.book import Book
from app.domain.repositories.book import BookRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase


class InMemoryBookRepository(BookRepository):
    """Guarda e devolve cópias (`replace`), como um banco de verdade faria.

    Assim, se um service alterar o livro e esquecer de chamar `update`, o teste
    percebe.
    """

    def __init__(self, database: InMemoryDatabase) -> None:
        self._database = database

    def add(self, book: Book) -> None:
        self._database.books[book.id] = replace(book)

    def update(self, book: Book) -> None:
        self._database.books[book.id] = replace(book)

    def get_by_id(self, book_id: str) -> Book | None:
        book = self._database.books.get(book_id)
        return replace(book) if book else None

    def get_by_isbn(self, isbn: str) -> Book | None:
        for book in self._database.books.values():
            if book.isbn == isbn:
                return replace(book)
        return None

    def list_all(self) -> list[Book]:
        books = sorted(self._database.books.values(), key=lambda book: (book.title, book.id))
        return [replace(book) for book in books]
