from dataclasses import replace

from app.domain.entities.loan import Loan
from app.domain.repositories.loan import LoanRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase


class InMemoryLoanRepository(LoanRepository):
    def __init__(self, database: InMemoryDatabase) -> None:
        self._database = database

    def add(self, loan: Loan) -> None:
        self._database.loans[loan.id] = replace(loan)

    def update(self, loan: Loan) -> None:
        self._database.loans[loan.id] = replace(loan)

    def get_by_id(self, loan_id: str) -> Loan | None:
        loan = self._database.loans.get(loan_id)
        return replace(loan) if loan else None

    def list_active(self) -> list[Loan]:
        active = [loan for loan in self._database.loans.values() if loan.return_date is None]
        active.sort(key=lambda loan: (loan.due_date, loan.id))
        return [replace(loan) for loan in active]

    def list_active_by_member(self, member_id: str) -> list[Loan]:
        return [loan for loan in self.list_active() if loan.member_id == member_id]
