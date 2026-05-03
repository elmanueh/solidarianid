from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from src.domain.exception.errors import ValidationError


@dataclass(slots=True, frozen=True)
class EventPlace:
    direction: str
    city: str
    country_code: str


@dataclass(slots=True, frozen=True)
class Objective:
    name: str
    action_id: str
    description: str
    quantity: int
    unit: str
    current_amount: int


@dataclass(slots=True, frozen=True)
class Event:
    id: str
    name: str
    description: str
    initial_date: datetime
    action_id: str
    place: EventPlace


@dataclass(slots=True, frozen=True)
class Action:
    id: str
    name: str
    description: str
    cause_id: str
    objectives: list[Objective] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    cause_description: str = ""


@dataclass(slots=True, frozen=True)
class Cause:
    id: str
    name: str
    description: str
    initial_date: datetime
    duration_days: int
    ods: list[int]
    community_id: str
    actions: list[Action] = field(default_factory=list)


@dataclass(slots=True, frozen=True)
class UserCreatedEvent:
    id: str
    type: str
    fullName: str
    username: str
    mobilePhone: str
    passwordHash: str
    city: str
    countryCode: str
    preferredSDGs: list[int]
    preferredCategories: list[str]
    durationPreferences: list[str]
    notificationsEnabled: bool
    occurredOn: str | None = None


@dataclass(slots=True, frozen=True)
class UserFullNameUpdatedEvent:
    id: str
    type: str
    fullName: str
    occurredOn: str | None = None


@dataclass(slots=True, frozen=True)
class UserUsernameUpdatedEvent:
    id: str
    type: str
    username: str
    occurredOn: str | None = None


@dataclass(slots=True, frozen=True)
class UserMobilePhoneUpdatedEvent:
    id: str
    type: str
    mobilePhone: str
    occurredOn: str | None = None


@dataclass(slots=True, frozen=True)
class UserLocationUpdatedEvent:
    id: str
    type: str
    city: str
    countryCode: str
    occurredOn: str | None = None


@dataclass(slots=True, frozen=True)
class UserPreferencesUpdatedEvent:
    id: str
    type: str
    preferredSDGs: list[int]
    preferredCategories: list[str]
    durationPreferences: list[str]
    notificationsEnabled: bool
    occurredOn: str | None = None


type UserEvent = (
    UserCreatedEvent
    | UserFullNameUpdatedEvent
    | UserUsernameUpdatedEvent
    | UserMobilePhoneUpdatedEvent
    | UserLocationUpdatedEvent
    | UserPreferencesUpdatedEvent
)


@dataclass(slots=True)
class User:
    id: str
    full_name: str = ""
    username: str = ""
    mobile_phone: str = ""
    password_hash: str = ""
    city: str = ""
    country_code: str = ""
    preferred_sdgs: list[int] = field(default_factory=list)
    preferred_categories: list[str] = field(default_factory=list)
    duration_preferences: list[str] = field(default_factory=lambda: ["any"])
    notifications_enabled: bool = True

    @classmethod
    def rehydrating(cls, id: str) -> User:
        return cls(id=id)

    def apply_event(self, event: UserEvent) -> None:
        if isinstance(event, UserCreatedEvent):
            self.full_name = event.fullName
            self.username = event.username
            self.mobile_phone = event.mobilePhone
            self.password_hash = event.passwordHash
            self.city = event.city
            self.country_code = event.countryCode
            self.preferred_sdgs = list(event.preferredSDGs)
            self.preferred_categories = list(event.preferredCategories)
            self.duration_preferences = list(event.durationPreferences)
            self.notifications_enabled = event.notificationsEnabled
            return

        if isinstance(event, UserFullNameUpdatedEvent):
            self.full_name = event.fullName
            return

        if isinstance(event, UserUsernameUpdatedEvent):
            self.username = event.username
            return

        if isinstance(event, UserMobilePhoneUpdatedEvent):
            self.mobile_phone = event.mobilePhone
            return

        if isinstance(event, UserLocationUpdatedEvent):
            self.city = event.city
            self.country_code = event.countryCode
            return

        if isinstance(event, UserPreferencesUpdatedEvent):
            self.preferred_sdgs = list(event.preferredSDGs)
            self.preferred_categories = list(event.preferredCategories)
            self.duration_preferences = list(event.durationPreferences)
            self.notifications_enabled = event.notificationsEnabled
            return

        raise ValidationError(f"Unsupported user event type: {type(event).__name__}")
