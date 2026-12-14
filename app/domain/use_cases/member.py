from abc import ABC, abstractmethod

from app.domain.entities.member import Member


class MemberUseCases(ABC):
    """Porta de entrada: o que o mundo externo pode pedir sobre membros."""

    @abstractmethod
    def register_member(self, name: str, email: str) -> Member: ...

    @abstractmethod
    def list_members(self) -> list[Member]: ...

    @abstractmethod
    def deactivate_member(self, member_id: str) -> Member: ...
