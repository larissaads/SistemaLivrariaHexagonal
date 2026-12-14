from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.use_cases.loan import LoanUseCases
from app.domain.use_cases.member import MemberUseCases
from app.infrastructure.container.container import Container
from app.infrastructure.schemas.loan import LoanOutput
from app.infrastructure.schemas.member import MemberInput, MemberOutput

router = APIRouter(prefix="/members", tags=["members"])

MemberUseCasesDep = Annotated[MemberUseCases, Depends(Provide[Container.member_use_cases])]
LoanUseCasesDep = Annotated[LoanUseCases, Depends(Provide[Container.loan_use_cases])]


@router.post("", response_model=MemberOutput, status_code=status.HTTP_201_CREATED)
@inject
def register_member(body: MemberInput, use_cases: MemberUseCasesDep) -> Member:
    return use_cases.register_member(body.name, body.email)


@router.get("", response_model=list[MemberOutput])
@inject
def list_members(use_cases: MemberUseCasesDep) -> list[Member]:
    return use_cases.list_members()


@router.patch("/{member_id}/deactivate", response_model=MemberOutput)
@inject
def deactivate_member(member_id: str, use_cases: MemberUseCasesDep) -> Member:
    return use_cases.deactivate_member(member_id)


@router.get("/{member_id}/loans", response_model=list[LoanOutput])
@inject
def list_member_active_loans(member_id: str, use_cases: LoanUseCasesDep) -> list[Loan]:
    return use_cases.list_member_active_loans(member_id)
