from abc import ABC, abstractmethod

from app.domain.entities.loan import Loan


class LoanRepository(ABC):
    """Porta de saída: o que o núcleo precisa para guardar e recuperar empréstimos.

    Não existe um `list_overdue` aqui de propósito: decidir o que é "atrasado" é
    regra de negócio (Loan.is_overdue). O repositório só entrega os ativos.
    """

    @abstractmethod
    def add(self, loan: Loan) -> None: ...

    @abstractmethod
    def update(self, loan: Loan) -> None: ...

    @abstractmethod
    def get_by_id(self, loan_id: str) -> Loan | None: ...

    @abstractmethod
    def list_active(self) -> list[Loan]:
        """Empréstimos não devolvidos, do vencimento mais antigo ao mais novo."""

    @abstractmethod
    def list_active_by_member(self, member_id: str) -> list[Loan]:
        """Como `list_active`, mas só os de um membro."""
