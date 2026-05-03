from fastapi import APIRouter, Depends, Query, status
from src.domain.usecases.get_user_recommendations_usecase import (
    GetRecommendationsUseCase,
)
from src.domain.usecases.summary_usecases import (
    GetActionSummaryUseCase,
    GetCauseSummaryUseCase,
)
from src.infrastructure.presentation.rest.dependencies import (
    get_action_summary_use_case,
    get_cause_summary_use_case,
    get_recommendations_use_case,
)
from src.infrastructure.presentation.rest.schemas import (
    RecommendedCauseResponse,
    RecommendationsResponse,
    SummaryResponse,
)

router = APIRouter(tags=["summaries"])


@router.get(
    "/ai/api/v1/causes/{causeId}/summary",
    response_model=SummaryResponse,
    status_code=status.HTTP_200_OK,
)
async def get_cause_summary(
    causeId: str,
    use_case: GetCauseSummaryUseCase = Depends(get_cause_summary_use_case),
) -> SummaryResponse:
    result = await use_case.execute(causeId)
    return SummaryResponse(id=result.id, summary=result.summary)


@router.get(
    "/ai/api/v1/actions/{actionId}/summary",
    response_model=SummaryResponse,
    status_code=status.HTTP_200_OK,
)
async def get_action_summary(
    actionId: str,
    use_case: GetActionSummaryUseCase = Depends(get_action_summary_use_case),
) -> SummaryResponse:
    result = await use_case.execute(actionId)
    return SummaryResponse(id=result.id, summary=result.summary)


@router.get(
    "/ai/api/v1/users/{userId}/recommendations",
    response_model=RecommendationsResponse,
    status_code=status.HTTP_200_OK,
)
async def get_user_recommendations(
    userId: str,
    limit: int = Query(default=3, ge=1, le=5),
    use_case: GetRecommendationsUseCase = Depends(get_recommendations_use_case),
) -> RecommendationsResponse:
    result = await use_case.execute(user_id=userId, limit=limit)
    return RecommendationsResponse(
        recommended_causes=[
            RecommendedCauseResponse(
                id=cause.id,
                name=cause.name,
                description=cause.description,
            )
            for cause in result.recommended_causes
        ]
    )
