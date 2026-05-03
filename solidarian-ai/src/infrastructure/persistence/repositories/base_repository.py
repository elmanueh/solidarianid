from typing import Any, Callable, Generic, TypeVar

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from kurrentdbclient import AsyncKurrentDBClient, RecordedEvent
from kurrentdbclient.exceptions import NotFoundError

from src.domain.ports.repositories import CrudRepository, EventsCrudRepository

DomainT = TypeVar("DomainT")
IdT = TypeVar("IdT")
OrmT = TypeVar("OrmT")


class SqlAlchemyRepository(
    CrudRepository[DomainT, IdT],
    Generic[DomainT, IdT, OrmT],
):
    def __init__(
        self,
        *,
        session: AsyncSession,
        orm_model: type[OrmT],
        id_column: Any,
        to_domain: Callable[[OrmT], DomainT],
        to_orm: Callable[[DomainT], OrmT],
        loader_options: tuple[Any, ...] = (),
    ) -> None:
        self._session = session
        self._orm_model = orm_model
        self._id_column = id_column
        self._to_domain = to_domain
        self._to_orm = to_orm
        self._loader_options = loader_options

    async def find_by_id(self, id: IdT) -> DomainT | None:
        stmt: Select[tuple[OrmT]] = select(self._orm_model).where(self._id_column == id)
        if self._loader_options:
            stmt = stmt.options(*self._loader_options)

        result = await self._session.execute(stmt)
        orm_entity = result.scalar_one_or_none()
        if orm_entity is None:
            return None

        return self._to_domain(orm_entity)

    async def create(self, domain_entity: DomainT) -> None:
        orm_entity = self._to_orm(domain_entity)
        self._session.add(orm_entity)
        await self._session.flush()


class KurrentDbRepository(EventsCrudRepository[DomainT, IdT]):
    def __init__(
        self,
        *,
        client: AsyncKurrentDBClient,
        stream_prefix: str,
        rehydrate: Callable[[IdT, tuple[RecordedEvent, ...]], DomainT | None],
    ) -> None:
        self._client = client
        self.stream_prefix = stream_prefix
        self._rehydrate = rehydrate

    def stream_name_for(self, id: IdT) -> str:
        return f"{self.stream_prefix}-{id}"

    async def find_by_id(self, id: IdT) -> DomainT | None:
        stream_name = self.stream_name_for(id)
        try:
            recorded_events = await self._client.get_stream(stream_name=stream_name)
        except NotFoundError:
            return None

        if not recorded_events:
            return None

        return self._rehydrate(id, recorded_events)

    async def create(self, domain_entity: DomainT) -> None:
        raise NotImplementedError(
            "KurrentDbRepository currently supports read-only rehydration via find_by_id()."
        )
