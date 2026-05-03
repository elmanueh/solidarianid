from typing import Protocol

from src.domain.model.summary import SummaryResult


class GetCauseSummaryUseCase(Protocol):
    async def execute(self, cause_id: str) -> SummaryResult: ...


class GetActionSummaryUseCase(Protocol):
    async def execute(self, action_id: str) -> SummaryResult: ...
