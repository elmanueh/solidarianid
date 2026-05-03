from typing import Protocol

from src.domain.model.entities import Action, Cause


class SummarizerPort(Protocol):
    async def summarize_cause(self, cause: Cause) -> str: ...

    async def summarize_action(self, action: Action) -> str: ...
