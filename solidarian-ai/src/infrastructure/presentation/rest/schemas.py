from pydantic import BaseModel


class SummaryResponse(BaseModel):
    id: str
    summary: str


class RecommendedCauseResponse(BaseModel):
    id: str
    name: str
    description: str


class RecommendationsResponse(BaseModel):
    recommended_causes: list[RecommendedCauseResponse]
