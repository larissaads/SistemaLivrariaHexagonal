import pytest

from app.application.services.book import BookService
from app.domain.entities.book import Book
from app.domain.exceptions.book import (
    BookNotFoundError,
    DuplicateIsbnError,
    InvalidBookDataError,
)

ISBN = "9788535910667"


def register(service: BookService, isbn: str = ISBN, title: str = "Dom Casmurro") -> Book:
    return service.register_book(title, "Machado de Assis", isbn, 2)


def test_registered_book_can_be_found_and_listed(book_service: BookService) -> None:
    book = register(book_service)

    assert book_service.get_book(book.id) == book
    assert book_service.list_books() == [book]


def test_rule_8_isbn_must_be_unique(book_service: BookService) -> None:
    register(book_service)

    with pytest.raises(DuplicateIsbnError):
        register(book_service, title="Outro título")

    assert len(book_service.list_books()) == 1


def test_rule_8_hyphens_do_not_disguise_a_repeated_isbn(book_service: BookService) -> None:
    register(book_service, isbn="9788535910667")

    with pytest.raises(DuplicateIsbnError):
        register(book_service, isbn="978-85-359-1066-7")


def test_update_total_copies_is_persisted(book_service: BookService) -> None:
    book = register(book_service)

    book_service.update_total_copies(book.id, 7)

    assert book_service.get_book(book.id).total_copies == 7


def test_unknown_book(book_service: BookService) -> None:
    with pytest.raises(BookNotFoundError):
        book_service.get_book("nao-existe")
    with pytest.raises(BookNotFoundError):
        book_service.update_total_copies("nao-existe", 1)


def test_invalid_data_is_rejected_before_saving(book_service: BookService) -> None:
    with pytest.raises(InvalidBookDataError):
        book_service.register_book("  ", "Machado de Assis", ISBN, 1)

    assert book_service.list_books() == []
