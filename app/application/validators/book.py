import re

from app.domain.exceptions.book import InvalidBookDataError

MAX_TITLE_LENGTH = 200
MAX_AUTHOR_LENGTH = 120
MAX_COPIES = 10_000


class BookValidator:
    """Confere e normaliza a entrada. Cada método devolve o valor limpo."""

    @staticmethod
    def validate_title(title: str) -> str:
        return _validate_text("título", title, MAX_TITLE_LENGTH)

    @staticmethod
    def validate_author(author: str) -> str:
        return _validate_text("autor", author, MAX_AUTHOR_LENGTH)

    @staticmethod
    def validate_total_copies(total_copies: int) -> int:
        if not 0 <= total_copies <= MAX_COPIES:
            raise InvalidBookDataError(
                f"A quantidade de cópias deve estar entre 0 e {MAX_COPIES}"
            )
        return total_copies

    @staticmethod
    def validate_isbn(isbn: str) -> str:
        """Aceita ISBN-10 ou ISBN-13, com ou sem hífens, e devolve sem hífens.

        Sem essa normalização, "978-85-359-1066-7" e "9788535910667" passariam
        como livros diferentes e furariam a regra do ISBN único.
        """
        normalized = re.sub(r"[\s-]", "", isbn).upper()
        if not (_is_valid_isbn_10(normalized) or _is_valid_isbn_13(normalized)):
            raise InvalidBookDataError(f"ISBN inválido: '{isbn}'")
        return normalized


def _validate_text(field: str, value: str, max_length: int) -> str:
    cleaned = value.strip()
    if not 1 <= len(cleaned) <= max_length:
        raise InvalidBookDataError(
            f"O campo {field} deve ter entre 1 e {max_length} caracteres"
        )
    return cleaned


def _is_valid_isbn_10(isbn: str) -> bool:
    """Soma ponderada com pesos 10..1, múltipla de 11. O "X" final vale 10."""
    if not re.fullmatch(r"[0-9]{9}[0-9X]", isbn):
        return False
    digits = [10 if char == "X" else int(char) for char in isbn]
    return sum(weight * digit for weight, digit in zip(range(10, 0, -1), digits)) % 11 == 0


def _is_valid_isbn_13(isbn: str) -> bool:
    """Soma ponderada com pesos alternados 1 e 3, múltipla de 10."""
    if not re.fullmatch(r"97[89][0-9]{10}", isbn):
        return False
    return sum(int(char) * (3 if i % 2 else 1) for i, char in enumerate(isbn)) % 10 == 0
