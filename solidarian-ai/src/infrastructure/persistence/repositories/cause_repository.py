from sqlalchemy import case, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.model.entities import Cause
from src.domain.ports.repositories import CauseRepositoryPort
from src.infrastructure.mappers.domain_mappers import DomainMapper
from src.infrastructure.persistence.models import ActionORM, CauseORM, CauseUserORM
from src.infrastructure.persistence.repositories.base_repository import (
    SqlAlchemyRepository,
)


class CauseSqlAlchemyRepository(
    SqlAlchemyRepository[Cause, str, CauseORM],
    CauseRepositoryPort,
):
    def __init__(self, session: AsyncSession, domain_mapper: DomainMapper) -> None:
        self._domain_mapper = domain_mapper
        super().__init__(
            session=session,
            orm_model=CauseORM,
            id_column=CauseORM.id,
            to_domain=self._domain_mapper.cause_from_orm,
            to_orm=self._domain_mapper.cause_to_orm,
            loader_options=(
                selectinload(CauseORM.actions).selectinload(ActionORM.objectives),
                selectinload(CauseORM.actions).selectinload(ActionORM.events),
            ),
        )

    async def find_recommendation_candidates(
        self,
        *,
        user_id: str,
        duration_preferences: list[str],
        limit: int,
    ) -> list[Cause]:
        normalized_preferences = {
            preference.strip().lower()
            for preference in duration_preferences
            if preference.strip()
        }
        include_any_duration = "any" in normalized_preferences

        duration_bucket = case(
            (CauseORM.duration_days < 30, "short_term"),
            (CauseORM.duration_days < 120, "medium_term"),
            else_="long_term",
        )

        association_exists = (
            select(CauseUserORM.cause_id)
            .where(
                CauseUserORM.cause_id == CauseORM.id,
                CauseUserORM.user_id == user_id,
            )
            .exists()
        )

        stmt = (
            select(CauseORM).where(~association_exists).options(*self._loader_options)
        )

        if not include_any_duration and normalized_preferences:
            stmt = stmt.where(duration_bucket.in_(normalized_preferences))

        stmt = stmt.order_by(CauseORM.id.asc()).limit(limit)

        result = await self._session.execute(stmt)
        causes = result.scalars().all()
        return [self._to_domain(cause) for cause in causes]
