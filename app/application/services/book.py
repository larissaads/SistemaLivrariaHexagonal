from app.application.validators.book import BookValidator
from app.domain.entities.book import Book
from app.domain.exceptions.book import BookNotFoundError, DuplicateIsbnError
from app.domain.ports.unit_of_work import UnitOfWork
from app.domain.repositories.book import BookRepository
from app.domain.use_cases.book import BookUseCases


class BookService(BookUseCases):
    def __init__(self, book_repository: BookRepository, unit_of_work: UnitOfWork) -> None:
        self._books = book_repository
        self._unit_of_work = unit_of_work

    def register_book(self, title: str, author: str, isbn: str, total_copies: int) -> Book:
        book = Book.create(
            title=BookValidator.validate_title(title),
            author=BookValidator.validate_author(author),
            isbn=BookValidator.validate_isbn(isbn),
            total_copies=BookValidator.validate_total_copies(total_copies),
        )
        with self._unit_of_work:
            # Regra 8: ISBN único. Fica no service porque depende dos outros
            # livros, algo que a entidade Book sozinha não enxerga.
            if self._books.get_by_isbn(book.isbn) is not None:
                raise DuplicateIsbnError(book.isbn)
            self._books.add(book)
        return book

    def list_books(self) -> list[Book]:
        with self._unit_of_work:
            return self._books.list_all()

    def get_book(self, book_id: str) -> Book:
        with self._unit_of_work:
            return self._find_book(book_id)

    def update_total_copies(self, book_id: str, total_copies: int) -> Book:
        total_copies = BookValidator.validate_total_copies(total_copies)
        with self._unit_of_work:
            book = self._find_book(book_id)
            book.change_total_copies(total_copies)
            self._books.update(book)
        return book

    def _find_book(self, book_id: str) -> Book:
        book = self._books.get_by_id(book_id)
        if book is None:
            raise BookNotFoundError(book_id)
        return book
