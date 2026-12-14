from app.domain.exceptions.base import BusinessRuleError, NotFoundError


class LoanNotFoundError(NotFoundError):
    def __init__(self, loan_id: str) -> None:
        super().__init__(f"Empréstimo '{loan_id}' não encontrado")


class LoanLimitExceededError(BusinessRuleError):
    def __init__(self, limit: int) -> None:
        super().__init__(f"O membro já atingiu o limite de {limit} empréstimos ativos")


class OverdueLoanError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("O membro tem empréstimo atrasado e não pode pegar outro livro")


class LoanAlreadyReturnedError(BusinessRuleError):
    def __init__(self, loan_id: str) -> None:
        super().__init__(f"O empréstimo '{loan_id}' já foi devolvido")
