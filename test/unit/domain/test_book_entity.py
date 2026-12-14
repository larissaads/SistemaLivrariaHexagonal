import pytest

from app.domain.entities.book import Book
from app.domain.exceptions.book import (
    BookUnavailableError,
    CopiesBelowLentError,
    InvalidBookDataError,
)


def make_book(total_copies: int = 2) -> Book:
    return Book.create("Dom Casmurro", "Machado de Assis", "9788535910667", total_copies)


def test_new_book_starts_with_every_copy_available() -> None:
    book = make_book(total_copies=2)

    assert (book.total_copies, book.available_copies) == (2, 2)


def test_rule_1_book_without_available_copies_cannot_be_lent() -> None:
    book = make_book(total_copies=1)
    book.lend()

    with pytest.raises(BookUnavailableError):
        book.lend()

    assert book.available_copies == 0


def test_rule_6_lending_and_giving_back_change_available_copies() -> None:
    book = make_book(total_copies=2)

    book.lend()
    assert book.available_copies == 1

    book.give_back()
    assert book.available_copies == 2


def test_changing_total_keeps_lent_copies_accounted_for() -> None:
    book = make_book(total_copies=3)
    book.lend()

    book.change_total_copies(5)

    assert (book.total_copies, book.available_copies, book.lent_copies) == (5, 4, 1)


def test_total_can_drop_to_exactly_the_lent_copies_but_not_below() -> None:
    book = make_book(total_copies=3)
    book.lend()
    book.lend()

    book.change_total_copies(2)
    assert book.available_copies == 0

    with pytest.raises(CopiesBelowLentError):
        book.change_total_copies(1)
    assert book.total_copies == 2


def test_negative_copies_are_rejected() -> None:
    with pytest.raises(InvalidBookDataError):
        make_book(total_copies=-1)
    with pytest.raises(InvalidBookDataError):
        make_book().change_total_copies(-1)
