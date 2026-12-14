from sqlalchemy import select
from sqlalchemy.orm import Session, scoped_session

from app.domain.entities.loan import Loan
from app.domain.repositories.loan import LoanRepository
from app.infrastructure.repositories.sqlalchemy.models import LoanModel

_ACTIVE_LOANS = (
    select(LoanModel)
    .where(LoanModel.return_date.is_(None))
    .order_by(LoanModel.due_date, LoanModel.id)
)


class SqlAlchemyLoanRepository(LoanRepository):
    def __init__(self, session: scoped_session[Session]) -> None:
        self._session = session

    def add(self, loan: Loan) -> None:
        self._session.add(_to_model(loan))
        self._session.flush()

    def update(self, loan: Loan) -> None:
        self._session.merge(_to_model(loan))

    def get_by_id(self, loan_id: str) -> Loan | None:
        model = self._session.get(LoanModel, loan_id)
        return _to_entity(model) if model else None

    def list_active(self) -> list[Loan]:
        return [_to_entity(model) for model in self._session.scalars(_ACTIVE_LOANS)]

    def list_active_by_member(self, member_id: str) -> list[Loan]:
        query = _ACTIVE_LOANS.where(LoanModel.member_id == member_id)
        return [_to_entity(model) for model in self._session.scalars(query)]


def _to_model(loan: Loan) -> LoanModel:
    return LoanModel(
        id=loan.id,
        book_id=loan.book_id,
        member_id=loan.member_id,
        loan_date=loan.loan_date,
        due_date=loan.due_date,
        return_date=loan.return_date,
    )


def _to_entity(model: LoanModel) -> Loan:
    return Loan(
        id=model.id,
        book_id=model.book_id,
        member_id=model.member_id,
        loan_date=model.loan_date,
        due_date=model.due_date,
        return_date=model.return_date,
    )
