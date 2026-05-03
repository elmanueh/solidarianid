from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.model.entities import Action
from src.domain.ports.repositories import ActionRepositoryPort
from src.infrastructure.mappers.domain_mappers import DomainMapper
from src.infrastructure.persistence.models import ActionORM
from src.infrastructure.persistence.repositories.base_repository import (
    SqlAlchemyRepository,
)


class ActionSqlAlchemyRepository(
    SqlAlchemyRepository[Action, str, ActionORM],
    ActionRepositoryPort,
):
    def __init__(self, session: AsyncSession, domain_mapper: DomainMapper) -> None:
        self._domain_mapper = domain_mapper
        super().__init__(
            session=session,
            orm_model=ActionORM,
            id_column=ActionORM.id,
            to_domain=self._to_domain,
            to_orm=self._domain_mapper.action_to_orm,
            loader_options=(
                selectinload(ActionORM.objectives),
                selectinload(ActionORM.events),
                selectinload(ActionORM.cause),
            ),
        )

    def _to_domain(self, action: ActionORM) -> Action:
        cause_description = action.cause.description if action.cause else ""
        return self._domain_mapper.action_from_orm(
            action,
            cause_description=cause_description,
        )
