from dataclasses import replace

from app.domain.entities.member import Member
from app.domain.repositories.member import MemberRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase


class InMemoryMemberRepository(MemberRepository):
    def __init__(self, database: InMemoryDatabase) -> None:
        self._database = database

    def add(self, member: Member) -> None:
        self._database.members[member.id] = replace(member)

    def update(self, member: Member) -> None:
        self._database.members[member.id] = replace(member)

    def get_by_id(self, member_id: str) -> Member | None:
        member = self._database.members.get(member_id)
        return replace(member) if member else None

    def list_all(self) -> list[Member]:
        members = sorted(self._database.members.values(), key=lambda m: (m.name, m.id))
        return [replace(member) for member in members]
