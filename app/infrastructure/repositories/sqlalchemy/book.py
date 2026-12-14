from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, scoped_session

from app.domain.entities.book import Book
from app.domain.exceptions.book import DuplicateIsbnError
from app.domain.repositories.book import BookRepository
from app.infrastructure.repositories.sqlalchemy.models import BookModel


class SqlAlchemyBookRepository(BookRepository):
    def __init__(self, session: scoped_session[Session]) -> None:
        self._session = session

    def add(self, book: Book) -> None:
        self._session.add(_to_model(book))
        try:
            self._session.flush()
        except IntegrityError as error:
            # A regra 8 é do BookService. Aqui só traduzimos a recusa do banco
            # para o vocabulário do domínio, caso dois cadastros cheguem juntos.
            raise DuplicateIsbnError(book.isbn) from error

    def update(self, book: Book) -> None:
        self._session.merge(_to_model(book))

    def get_by_id(self, book_id: str) -> Book | None:
        model = self._session.get(BookModel, book_id)
        return _to_entity(model) if model else None

    def get_by_isbn(self, isbn: str) -> Book | None:
        model = self._session.scalar(select(BookModel).where(BookModel.isbn == isbn))
        return _to_entity(model) if model else None

    def list_all(self) -> list[Book]:
        query = select(BookModel).order_by(BookModel.title, BookModel.id)
        return [_to_entity(model) for model in self._session.scalars(query)]


def _to_model(book: Book) -> BookModel:
    return BookModel(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
    )


def _to_entity(model: BookModel) -> Book:
    return Book(
        id=model.id,
        title=model.title,
        author=model.author,
        isbn=model.isbn,
        total_copies=model.total_copies,
        available_copies=model.available_copies,
    )
