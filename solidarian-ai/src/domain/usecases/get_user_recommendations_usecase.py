from typing import Protocol

from src.domain.model.recommendations import RecommendationResult


class GetRecommendationsUseCase(Protocol):
    async def execute(self, user_id: str, limit: int) -> RecommendationResult: ...
