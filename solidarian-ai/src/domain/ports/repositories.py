from typing import Protocol, TypeVar

from src.domain.model.entities import Action, Cause, User

T = TypeVar("T")
K = TypeVar("K", contravariant=True)


class CrudRepository(Protocol[T, K]):
    async def find_by_id(self, id: K) -> T | None: ...

    async def create(self, domain_entity: T) -> None: ...


class EventsCrudRepository(Protocol[T, K]):
    stream_prefix: str

    def stream_name_for(self, id: K) -> str: ...

    async def find_by_id(self, id: K) -> T | None: ...

    async def create(self, domain_entity: T) -> None: ...


class CauseRepositoryPort(CrudRepository[Cause, str], Protocol):
    async def find_recommendation_candidates(
        self,
        *,
        user_id: str,
        duration_preferences: list[str],
        limit: int,
    ) -> list[Cause]: ...


class ActionRepositoryPort(CrudRepository[Action, str], Protocol):
    pass


class UsersRepositoryPort(EventsCrudRepository[User, str], Protocol):
    pass
