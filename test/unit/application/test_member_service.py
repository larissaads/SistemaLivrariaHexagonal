import pytest

from app.application.services.member import MemberService
from app.domain.exceptions.member import InvalidMemberDataError, MemberNotFoundError


def test_registered_members_are_listed_by_name(member_service: MemberService) -> None:
    bia = member_service.register_member("Bia", "bia@example.com")
    ana = member_service.register_member("Ana", "ana@example.com")

    assert member_service.list_members() == [ana, bia]


def test_deactivation_is_persisted(member_service: MemberService) -> None:
    member = member_service.register_member("Ana", "ana@example.com")

    member_service.deactivate_member(member.id)

    assert member_service.list_members()[0].active is False


def test_unknown_member(member_service: MemberService) -> None:
    with pytest.raises(MemberNotFoundError):
        member_service.deactivate_member("nao-existe")


def test_invalid_email_is_rejected(member_service: MemberService) -> None:
    with pytest.raises(InvalidMemberDataError):
        member_service.register_member("Ana", "ana-sem-arroba")
