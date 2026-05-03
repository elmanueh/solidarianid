from functools import lru_cache

from fastapi import Depends, Request
from kurrentdbclient import AsyncKurrentDBClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.usecases_impl.get_user_recommendations_usecase_impl import (
    GetRecommendationsUseCaseImpl,
)
from src.application.usecases_impl.summary_usecases_impl import (
    GetActionSummaryUseCaseImpl,
    GetCauseSummaryUseCaseImpl,
)
from src.domain.ports.repositories import (
    ActionRepositoryPort,
    CauseRepositoryPort,
    UsersRepositoryPort,
)
from src.domain.ports.summarizer import SummarizerPort
from src.domain.usecases.get_user_recommendations_usecase import (
    GetRecommendationsUseCase,
)
from src.domain.usecases.summary_usecases import (
    GetActionSummaryUseCase,
    GetCauseSummaryUseCase,
)
from src.infrastructure.mappers.domain_mappers import DomainMapper
from src.infrastructure.persistence.database import get_db_session
from src.infrastructure.persistence.repositories.action_repository import (
    ActionSqlAlchemyRepository,
)
from src.infrastructure.persistence.repositories.cause_repository import (
    CauseSqlAlchemyRepository,
)
from src.infrastructure.persistence.repositories.user_repository_kurrentdb_adapter import (
    UserRepositoryKurrentDbAdapter,
)
from src.infrastructure.summarization.qwen_summarizer import QwenSummarizer
from src.shared.config.settings import Settings, get_settings


@lru_cache
def get_domain_mapper() -> DomainMapper:
    return DomainMapper()


def get_summarizer(request: Request) -> SummarizerPort:
    summarizer = getattr(request.app.state, "summarizer", None)
    if summarizer is None:
        summarizer = QwenSummarizer(get_settings())
        summarizer.warm_up()
        request.app.state.summarizer = summarizer

    return summarizer


@lru_cache
def get_kurrent_client() -> AsyncKurrentDBClient:
    settings = get_settings()
    return AsyncKurrentDBClient(uri=settings.kurrentdb_database_url)


def get_cause_repository(
    session: AsyncSession = Depends(get_db_session),
    mapper: DomainMapper = Depends(get_domain_mapper),
) -> CauseRepositoryPort:
    return CauseSqlAlchemyRepository(session=session, domain_mapper=mapper)


def get_action_repository(
    session: AsyncSession = Depends(get_db_session),
    mapper: DomainMapper = Depends(get_domain_mapper),
) -> ActionRepositoryPort:
    return ActionSqlAlchemyRepository(session=session, domain_mapper=mapper)


async def get_users_repository(
    client: AsyncKurrentDBClient = Depends(get_kurrent_client),
) -> UsersRepositoryPort:
    await client.connect()
    return UserRepositoryKurrentDbAdapter(client=client)


def get_cause_summary_use_case(
    repository: CauseRepositoryPort = Depends(get_cause_repository),
    summarizer: SummarizerPort = Depends(get_summarizer),
) -> GetCauseSummaryUseCase:
    return GetCauseSummaryUseCaseImpl(
        cause_repository=repository,
        summarizer=summarizer,
    )


def get_action_summary_use_case(
    repository: ActionRepositoryPort = Depends(get_action_repository),
    summarizer: SummarizerPort = Depends(get_summarizer),
) -> GetActionSummaryUseCase:
    return GetActionSummaryUseCaseImpl(
        action_repository=repository,
        summarizer=summarizer,
    )


def get_recommendations_use_case(
    causes_repository: CauseRepositoryPort = Depends(get_cause_repository),
    users_repository: UsersRepositoryPort = Depends(get_users_repository),
) -> GetRecommendationsUseCase:
    return GetRecommendationsUseCaseImpl(
        causes_repository=causes_repository,
        users_repository=users_repository,
    )


def get_app_settings() -> Settings:
    return get_settings()
