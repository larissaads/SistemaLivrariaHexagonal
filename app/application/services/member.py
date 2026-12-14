from app.application.validators.member import MemberValidator
from app.domain.entities.member import Member
from app.domain.exceptions.member import MemberNotFoundError
from app.domain.ports.unit_of_work import UnitOfWork
from app.domain.repositories.member import MemberRepository
from app.domain.use_cases.member import MemberUseCases


class MemberService(MemberUseCases):
    def __init__(self, member_repository: MemberRepository, unit_of_work: UnitOfWork) -> None:
        self._members = member_repository
        self._unit_of_work = unit_of_work

    def register_member(self, name: str, email: str) -> Member:
        member = Member.create(
            name=MemberValidator.validate_name(name),
            email=MemberValidator.validate_email(email),
        )
        with self._unit_of_work:
            self._members.add(member)
        return member

    def list_members(self) -> list[Member]:
        with self._unit_of_work:
            return self._members.list_all()

    def deactivate_member(self, member_id: str) -> Member:
        with self._unit_of_work:
            member = self._members.get_by_id(member_id)
            if member is None:
                raise MemberNotFoundError(member_id)
            member.deactivate()
            self._members.update(member)
        return member
