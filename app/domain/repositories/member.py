from abc import ABC, abstractmethod

from app.domain.entities.member import Member


class MemberRepository(ABC):
    """Porta de saída: o que o núcleo precisa para guardar e recuperar membros."""

    @abstractmethod
    def add(self, member: Member) -> None: ...

    @abstractmethod
    def update(self, member: Member) -> None: ...

    @abstractmethod
    def get_by_id(self, member_id: str) -> Member | None: ...

    @abstractmethod
    def list_all(self) -> list[Member]:
        """Todos os membros, em ordem de nome."""
