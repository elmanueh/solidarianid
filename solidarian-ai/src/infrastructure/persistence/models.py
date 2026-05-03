from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.persistence.database import Base


class CauseORM(Base):
    __tablename__ = "cause"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    initial_date: Mapped[datetime] = mapped_column(
        "initialDate", DateTime(timezone=True)
    )
    duration_days: Mapped[int] = mapped_column("durationDays", Integer, nullable=False)
    ods: Mapped[list[int]] = mapped_column(JSON, default=list)
    community_id: Mapped[str] = mapped_column("communityId", String, nullable=False)

    actions: Mapped[list[ActionORM]] = relationship(
        back_populates="cause",
        cascade="all, delete-orphan",
    )


class CauseUserORM(Base):
    __tablename__ = "cause_user"

    cause_id: Mapped[str] = mapped_column(
        "causeId",
        ForeignKey("cause.id"),
        primary_key=True,
    )
    user_id: Mapped[str] = mapped_column("userId", String, primary_key=True)


class ActionORM(Base):
    __tablename__ = "action"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    cause_id: Mapped[str] = mapped_column(
        "causeId",
        ForeignKey("cause.id"),
        nullable=False,
    )

    cause: Mapped[CauseORM] = relationship(back_populates="actions")
    objectives: Mapped[list[ObjectiveORM]] = relationship(
        back_populates="action",
        cascade="all, delete-orphan",
    )
    events: Mapped[list[EventORM]] = relationship(
        back_populates="action",
        cascade="all, delete-orphan",
    )


class ObjectiveORM(Base):
    __tablename__ = "objective"

    name: Mapped[str] = mapped_column(String, primary_key=True)
    action_id: Mapped[str] = mapped_column(
        "actionId",
        ForeignKey("action.id"),
        primary_key=True,
    )
    description: Mapped[str] = mapped_column(String, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit: Mapped[str] = mapped_column(String, nullable=False)
    current_amount: Mapped[int] = mapped_column(
        "currentAmount", Integer, nullable=False
    )

    action: Mapped[ActionORM] = relationship(back_populates="objectives")


class EventORM(Base):
    __tablename__ = "event"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    initial_date: Mapped[datetime] = mapped_column(
        "initialDate", DateTime(timezone=True)
    )

    place_direction: Mapped[str] = mapped_column(
        "placeDirection", String, nullable=False
    )
    place_city: Mapped[str] = mapped_column("placeCity", String, nullable=False)
    place_country_code: Mapped[str] = mapped_column(
        "placeCountrycode", String, nullable=False
    )

    action_id: Mapped[str] = mapped_column(
        "actionId",
        ForeignKey("action.id"),
        nullable=False,
    )
    action: Mapped[ActionORM] = relationship(back_populates="events")
