from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class RecommendedCause:
    id: str
    name: str
    description: str


@dataclass(slots=True, frozen=True)
class RecommendationResult:
    recommended_causes: list[RecommendedCause]
