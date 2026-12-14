from app.domain.exceptions.base import BusinessRuleError, InvalidDataError, NotFoundError


class BookNotFoundError(NotFoundError):
    def __init__(self, book_id: str) -> None:
        super().__init__(f"Livro '{book_id}' não encontrado")


class BookUnavailableError(BusinessRuleError):
    def __init__(self, title: str) -> None:
        super().__init__(f"O livro '{title}' não tem cópias disponíveis")


class DuplicateIsbnError(BusinessRuleError):
    def __init__(self, isbn: str) -> None:
        super().__init__(f"Já existe um livro com o ISBN {isbn}")


class CopiesBelowLentError(BusinessRuleError):
    def __init__(self, requested: int, lent: int) -> None:
        super().__init__(
            f"O total não pode ser {requested}: há {lent} cópia(s) emprestada(s)"
        )


class InvalidBookDataError(InvalidDataError):
    pass
