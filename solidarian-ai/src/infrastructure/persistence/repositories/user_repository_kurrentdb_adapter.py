from kurrentdbclient import AsyncKurrentDBClient, RecordedEvent

from src.domain.model.entities import User
from src.domain.ports.repositories import UsersRepositoryPort
from src.infrastructure.mappers.object_mapper_facade import ObjectMapperFacade
from src.infrastructure.mappers.user_event_mapper import UserEventMapper
from src.infrastructure.persistence.repositories.base_repository import (
    KurrentDbRepository,
)


class UserRepositoryKurrentDbAdapter(
    KurrentDbRepository[User, str],
    UsersRepositoryPort,
):
    def __init__(
        self,
        *,
        client: AsyncKurrentDBClient,
        object_mapper: ObjectMapperFacade | None = None,
    ) -> None:
        self._event_mapper = UserEventMapper(object_mapper=object_mapper)
        super().__init__(
            client=client,
            stream_prefix="user",
            rehydrate=self._rehydrate_user,
        )

    def _rehydrate_user(
        self,
        user_id: str,
        recorded_events: tuple[RecordedEvent, ...],
    ) -> User:
        return self._event_mapper.to_user(
            user_id=user_id,
            recorded_events=recorded_events,
        )
