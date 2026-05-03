from functools import lru_cache
from pathlib import Path

import joblib
from scipy import sparse
from scipy.sparse import spmatrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.domain.exception.errors import EntityNotFoundError, ValidationError
from src.domain.model.entities import Cause, User
from src.domain.model.recommendations import RecommendedCause, RecommendationResult
from src.domain.ports.repositories import CauseRepositoryPort, UsersRepositoryPort
from src.domain.usecases.get_user_recommendations_usecase import (
    GetRecommendationsUseCase,
)

DEFAULT_CANDIDATES_LIMIT = 20


@lru_cache(maxsize=1)
def _load_vectorizer(path: str) -> TfidfVectorizer:
    vectorizer = joblib.load(path)
    if not isinstance(vectorizer, TfidfVectorizer):
        raise ValidationError("Persisted TF-IDF vectorizer has an invalid format")
    return vectorizer


@lru_cache(maxsize=1)
def _load_matrix(path: str) -> spmatrix:
    return sparse.load_npz(path)


def _build_user_text(user: User) -> str:
    duration_tokens = [token.strip().lower() for token in user.duration_preferences]
    sdg_tokens = [f"ods_{sdg}" for sdg in user.preferred_sdgs]
    category_tokens = [token.strip().lower() for token in user.preferred_categories]

    tokens = [
        token for token in [*duration_tokens, *sdg_tokens, *category_tokens] if token
    ]
    return " ".join(tokens)


def _build_cause_text(cause: Cause) -> str:
    ods_tokens = [f"ods_{value}" for value in cause.ods]
    tokens = [
        cause.name.strip().lower(),
        cause.description.strip().lower(),
        *ods_tokens,
    ]
    return " ".join(token for token in tokens if token)


class GetRecommendationsUseCaseImpl(GetRecommendationsUseCase):
    def __init__(
        self,
        *,
        causes_repository: CauseRepositoryPort,
        users_repository: UsersRepositoryPort,
        candidates_limit: int = DEFAULT_CANDIDATES_LIMIT,
        vectorizer_path: Path | None = None,
        matrix_path: Path | None = None,
    ) -> None:
        project_root = Path(__file__).resolve().parents[3]
        artifacts_dir = project_root / "tf-idf"

        self._causes_repository = causes_repository
        self._users_repository = users_repository
        self._candidates_limit = candidates_limit
        self._vectorizer_path = (
            vectorizer_path or artifacts_dir / "tfidf_vectorizer.joblib"
        )
        self._matrix_path = matrix_path or artifacts_dir / "causes_tfidf_matrix.npz"

    async def execute(self, user_id: str, limit: int) -> RecommendationResult:
        if limit < 1:
            raise ValidationError("Parameter 'limit' must be greater than 0")

        if not self._vectorizer_path.exists() or not self._matrix_path.exists():
            raise ValidationError("Persisted TF-IDF artifacts were not found")

        user = await self._users_repository.find_by_id(user_id)
        if user is None:
            raise EntityNotFoundError("User", user_id)

        candidate_causes = await self._causes_repository.find_recommendation_candidates(
            user_id=user.id,
            duration_preferences=user.duration_preferences,
            limit=self._candidates_limit,
        )
        if not candidate_causes:
            return RecommendationResult(recommended_causes=[])

        vectorizer = _load_vectorizer(str(self._vectorizer_path.resolve()))
        persisted_matrix = _load_matrix(str(self._matrix_path.resolve()))
        if persisted_matrix.shape[1] != len(vectorizer.get_feature_names_out()):
            raise ValidationError(
                "Persisted TF-IDF artifacts are inconsistent and cannot be used"
            )

        user_text = _build_user_text(user) or "any"
        user_vector = vectorizer.transform([user_text])

        causes_text = [_build_cause_text(cause) for cause in candidate_causes]
        cause_vectors = vectorizer.transform(causes_text)
        similarities = cosine_similarity(user_vector, cause_vectors)[0]

        ranked_indexes = similarities.argsort()[::-1][:limit]
        recommended_causes = [
            RecommendedCause(
                id=candidate_causes[index].id,
                name=candidate_causes[index].name,
                description=candidate_causes[index].description,
            )
            for index in ranked_indexes
        ]

        return RecommendationResult(recommended_causes=recommended_causes)
