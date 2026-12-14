from sqlalchemy import select
from sqlalchemy.orm import Session, scoped_session

from app.domain.entities.member import Member
from app.domain.repositories.member import MemberRepository
from app.infrastructure.repositories.sqlalchemy.models import MemberModel


class SqlAlchemyMemberRepository(MemberRepository):
    def __init__(self, session: scoped_session[Session]) -> None:
        self._session = session

    def add(self, member: Member) -> None:
        self._session.add(_to_model(member))
        self._session.flush()

    def update(self, member: Member) -> None:
        self._session.merge(_to_model(member))

    def get_by_id(self, member_id: str) -> Member | None:
        model = self._session.get(MemberModel, member_id)
        return _to_entity(model) if model else None

    def list_all(self) -> list[Member]:
        query = select(MemberModel).order_by(MemberModel.name, MemberModel.id)
        return [_to_entity(model) for model in self._session.scalars(query)]


def _to_model(member: Member) -> MemberModel:
    return MemberModel(
        id=member.id, name=member.name, email=member.email, active=member.active
    )


def _to_entity(model: MemberModel) -> Member:
    return Member(id=model.id, name=model.name, email=model.email, active=model.active)
