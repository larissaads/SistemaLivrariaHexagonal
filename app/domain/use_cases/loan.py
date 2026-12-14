from abc import ABC, abstractmethod

from app.domain.entities.loan import Loan


class LoanUseCases(ABC):
    """Porta de entrada: o que o mundo externo pode pedir sobre empréstimos."""

    @abstractmethod
    def lend_book(self, book_id: str, member_id: str) -> Loan: ...

    @abstractmethod
    def return_book(self, loan_id: str) -> Loan: ...

    @abstractmethod
    def list_member_active_loans(self, member_id: str) -> list[Loan]: ...

    @abstractmethod
    def list_overdue_loans(self) -> list[Loan]: ...
