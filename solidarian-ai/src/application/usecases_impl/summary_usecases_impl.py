from src.domain.exception.errors import EntityNotFoundError, SummarizationError
from src.domain.model.summary import SummaryResult
from src.domain.ports.repositories import ActionRepositoryPort, CauseRepositoryPort
from src.domain.ports.summarizer import SummarizerPort
from src.domain.usecases.summary_usecases import (
    GetActionSummaryUseCase,
    GetCauseSummaryUseCase,
)


class GetCauseSummaryUseCaseImpl(GetCauseSummaryUseCase):
    def __init__(
        self,
        cause_repository: CauseRepositoryPort,
        summarizer: SummarizerPort,
    ) -> None:
        self._cause_repository = cause_repository
        self._summarizer = summarizer

    async def execute(self, cause_id: str) -> SummaryResult:
        cause = await self._cause_repository.find_by_id(cause_id)
        if cause is None:
            raise EntityNotFoundError("Cause", cause_id)

        summary = await self._summarizer.summarize_cause(cause)
        if not summary:
            raise SummarizationError("Cause summary generation failed")

        return SummaryResult(id=cause_id, summary=summary)


class GetActionSummaryUseCaseImpl(GetActionSummaryUseCase):
    def __init__(
        self,
        action_repository: ActionRepositoryPort,
        summarizer: SummarizerPort,
    ) -> None:
        self._action_repository = action_repository
        self._summarizer = summarizer

    async def execute(self, action_id: str) -> SummaryResult:
        action = await self._action_repository.find_by_id(action_id)
        if action is None:
            raise EntityNotFoundError("Action", action_id)

        summary = await self._summarizer.summarize_action(action)
        if not summary:
            raise SummarizationError("Action summary generation failed")

        return SummaryResult(id=action_id, summary=summary)
