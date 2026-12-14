import pytest

from app.application.validators.book import MAX_COPIES, MAX_TITLE_LENGTH, BookValidator
from app.application.validators.member import MemberValidator
from app.domain.exceptions.book import InvalidBookDataError
from app.domain.exceptions.member import InvalidMemberDataError


@pytest.mark.parametrize(
    ("isbn", "normalized"),
    [
        ("9788535910667", "9788535910667"),
        ("978-85-359-1066-7", "9788535910667"),
        ("0-306-40615-2", "0306406152"),
        ("0-8044-2957-x", "080442957X"),
    ],
)
def test_valid_isbn_is_normalized(isbn: str, normalized: str) -> None:
    assert BookValidator.validate_isbn(isbn) == normalized


@pytest.mark.parametrize(
    "isbn",
    [
        "",
        "123",
        "9788535910668",  # dígito verificador do ISBN-13 errado
        "0306406153",  # dígito verificador do ISBN-10 errado
        "X306406152",  # X só vale na última posição
        "1234567890128",  # ISBN-13 começa com 978 ou 979
        "abcdefghij",
    ],
)
def test_invalid_isbn(isbn: str) -> None:
    with pytest.raises(InvalidBookDataError):
        BookValidator.validate_isbn(isbn)


def test_title_is_trimmed_and_limited() -> None:
    assert BookValidator.validate_title("  Dom Casmurro ") == "Dom Casmurro"
    assert BookValidator.validate_title("a" * MAX_TITLE_LENGTH)
    for title in ("", "   ", "a" * (MAX_TITLE_LENGTH + 1)):
        with pytest.raises(InvalidBookDataError):
            BookValidator.validate_title(title)


def test_total_copies_range() -> None:
    assert BookValidator.validate_total_copies(0) == 0
    assert BookValidator.validate_total_copies(MAX_COPIES) == MAX_COPIES
    for total_copies in (-1, MAX_COPIES + 1):
        with pytest.raises(InvalidBookDataError):
            BookValidator.validate_total_copies(total_copies)


@pytest.mark.parametrize("email", ["", "ana", "ana@", "@example.com", "ana@example", "a b@x.com"])
def test_invalid_email(email: str) -> None:
    with pytest.raises(InvalidMemberDataError):
        MemberValidator.validate_email(email)


def test_valid_email() -> None:
    assert MemberValidator.validate_email(" ana@mail.example.com ") == "ana@mail.example.com"
