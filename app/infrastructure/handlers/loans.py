from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.domain.entities.loan import Loan
from app.domain.use_cases.loan import LoanUseCases
from app.infrastructure.container.container import Container
from app.infrastructure.schemas.loan import LoanInput, LoanOutput

router = APIRouter(prefix="/loans", tags=["loans"])

LoanUseCasesDep = Annotated[LoanUseCases, Depends(Provide[Container.loan_use_cases])]


@router.post("", response_model=LoanOutput, status_code=status.HTTP_201_CREATED)
@inject
def lend_book(body: LoanInput, use_cases: LoanUseCasesDep) -> Loan:
    return use_cases.lend_book(body.book_id, body.member_id)


@router.post("/{loan_id}/return", response_model=LoanOutput)
@inject
def return_book(loan_id: str, use_cases: LoanUseCasesDep) -> Loan:
    return use_cases.return_book(loan_id)


@router.get("/overdue", response_model=list[LoanOutput])
@inject
def list_overdue_loans(use_cases: LoanUseCasesDep) -> list[Loan]:
    return use_cases.list_overdue_loans()
