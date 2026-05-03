from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class SummaryResult:
    id: str
    summary: str
