import json
from typing import Any

from kurrentdbclient import RecordedEvent

from src.domain.exception.errors import ValidationError
from src.domain.model.entities import (
    User,
    UserCreatedEvent,
    UserEvent,
    UserFullNameUpdatedEvent,
    UserLocationUpdatedEvent,
    UserMobilePhoneUpdatedEvent,
    UserPreferencesUpdatedEvent,
    UserUsernameUpdatedEvent,
)
from src.infrastructure.mappers.object_mapper_facade import ObjectMapperFacade


class UserEventMapper:
    def __init__(self, object_mapper: ObjectMapperFacade | None = None) -> None:
        self._object_mapper = object_mapper or ObjectMapperFacade()

    def to_user(
        self, *, user_id: str, recorded_events: tuple[RecordedEvent, ...]
    ) -> User:
        user = User.rehydrating(id=user_id)
        for recorded_event in sorted(
            recorded_events, key=lambda event: event.stream_position
        ):
            domain_event = self.map_recorded_event(
                user_id=user_id,
                recorded_event=recorded_event,
            )
            user.apply_event(domain_event)
        return user

    def map_recorded_event(
        self, *, user_id: str, recorded_event: RecordedEvent
    ) -> UserEvent:
        payload = self._payload_from_recorded_event(recorded_event)
        payload.setdefault("id", user_id)
        payload.setdefault("type", recorded_event.type)

        event_type = payload["type"]

        try:
            if event_type == UserCreatedEvent.__name__:
                return self._object_mapper.map(payload, UserCreatedEvent)
            if event_type == UserFullNameUpdatedEvent.__name__:
                return self._object_mapper.map(payload, UserFullNameUpdatedEvent)
            if event_type == UserUsernameUpdatedEvent.__name__:
                return self._object_mapper.map(payload, UserUsernameUpdatedEvent)
            if event_type == UserMobilePhoneUpdatedEvent.__name__:
                return self._object_mapper.map(payload, UserMobilePhoneUpdatedEvent)
            if event_type == UserLocationUpdatedEvent.__name__:
                return self._object_mapper.map(payload, UserLocationUpdatedEvent)
            if event_type == UserPreferencesUpdatedEvent.__name__:
                return self._object_mapper.map(payload, UserPreferencesUpdatedEvent)
        except (TypeError, ValueError) as exc:
            raise ValidationError(
                f"Invalid payload for user event '{event_type}': {exc}"
            ) from exc

        raise ValidationError(f"Unsupported user event type: {event_type}")

    @staticmethod
    def _payload_from_recorded_event(recorded_event: RecordedEvent) -> dict[str, Any]:
        if not recorded_event.data:
            return {}

        try:
            decoded = json.loads(recorded_event.data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValidationError(
                "Recorded user event data is not valid JSON UTF-8"
            ) from exc

        if not isinstance(decoded, dict):
            raise ValidationError("Recorded user event payload must be a JSON object")

        return decoded
