from datetime import UTC, datetime

from src.domain.model.entities import Action, Cause, Event, EventPlace, Objective
from src.infrastructure.mappers.object_mapper_facade import ObjectMapperFacade
from src.infrastructure.persistence.models import (
    ActionORM,
    CauseORM,
    EventORM,
    ObjectiveORM,
)


class DomainMapper:
    def __init__(self, object_mapper: ObjectMapperFacade | None = None) -> None:
        self._object_mapper = object_mapper or ObjectMapperFacade()

    def objective_from_orm(self, objective: ObjectiveORM) -> Objective:
        return self._object_mapper.map(
            {
                "name": objective.name,
                "action_id": objective.action_id,
                "description": objective.description,
                "quantity": objective.quantity,
                "unit": objective.unit,
                "current_amount": objective.current_amount,
            },
            Objective,
        )

    def objective_to_orm(self, objective: Objective) -> ObjectiveORM:
        return ObjectiveORM(
            name=objective.name,
            action_id=objective.action_id,
            description=objective.description,
            quantity=objective.quantity,
            unit=objective.unit,
            current_amount=objective.current_amount,
        )

    def event_from_orm(self, event: EventORM) -> Event:
        place = self._object_mapper.map(
            {
                "direction": event.place_direction,
                "city": event.place_city,
                "country_code": event.place_country_code,
            },
            EventPlace,
        )
        return self._object_mapper.map(
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "initial_date": event.initial_date,
                "action_id": event.action_id,
                "place": place,
            },
            Event,
        )

    def event_to_orm(self, event: Event) -> EventORM:
        return EventORM(
            id=event.id,
            name=event.name,
            description=event.description,
            initial_date=event.initial_date,
            place_direction=event.place.direction,
            place_city=event.place.city,
            place_country_code=event.place.country_code,
            action_id=event.action_id,
        )

    def action_from_orm(self, action: ActionORM, cause_description: str = "") -> Action:
        objectives = [
            self.objective_from_orm(objective)
            for objective in sorted(action.objectives, key=lambda item: item.name)
        ]
        events = [
            self.event_from_orm(event)
            for event in sorted(action.events, key=lambda item: item.id)
        ]
        return self._object_mapper.map(
            {
                "id": action.id,
                "name": action.name,
                "description": action.description,
                "cause_id": action.cause_id,
                "objectives": objectives,
                "events": events,
                "cause_description": cause_description,
            },
            Action,
        )

    def action_to_orm(self, action: Action) -> ActionORM:
        action_orm = ActionORM(
            id=action.id,
            name=action.name,
            description=action.description,
            cause_id=action.cause_id,
        )
        action_orm.objectives = [
            self.objective_to_orm(objective) for objective in action.objectives
        ]
        action_orm.events = [self.event_to_orm(event) for event in action.events]
        return action_orm

    def cause_from_orm(self, cause: CauseORM) -> Cause:
        actions = [
            self.action_from_orm(action)
            for action in sorted(cause.actions, key=lambda item: item.id)
        ]
        raw_ods = cause.ods or []
        parsed_ods = [int(value) for value in raw_ods if str(value).isdigit()]
        return self._object_mapper.map(
            {
                "id": cause.id,
                "name": cause.name,
                "description": cause.description,
                "initial_date": cause.initial_date or datetime.now(UTC),
                "duration_days": cause.duration_days,
                "ods": parsed_ods,
                "community_id": cause.community_id,
                "actions": actions,
            },
            Cause,
        )

    def cause_to_orm(self, cause: Cause) -> CauseORM:
        cause_orm = CauseORM(
            id=cause.id,
            name=cause.name,
            description=cause.description,
            initial_date=cause.initial_date,
            duration_days=cause.duration_days,
            ods=cause.ods,
            community_id=cause.community_id,
        )
        cause_orm.actions = [self.action_to_orm(action) for action in cause.actions]
        for action in cause_orm.actions:
            action.cause_id = cause.id
        return cause_orm
