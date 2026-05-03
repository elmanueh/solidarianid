from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Solidarian AI"
    app_version: str = "0.1.0"
    postgresql_database_url: str = Field(
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_CAUSES_AND_ACTIONS_DATABASE_URL", "DATABASE_URL"
        ),
    )
    kurrentdb_database_url: str = Field(
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_KURRENTDB_DATABASE_URL", "KURRENTDB_DATABASE_URL"
        ),
    )
    qwen_model_name: str = Field(
        default="Qwen/Qwen3-0.6B",
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_QWEN_MODEL_NAME",
            "QWEN_MODEL_NAME",
        ),
    )
    qwen_local_dir: str = Field(
        default="models/qwen3_0_6b",
        validation_alias=AliasChoices("SOLIDARIAN_AI_QWEN_LOCAL_DIR", "QWEN_LOCAL_DIR"),
    )
    max_source_words: int = Field(
        default=180,
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_MAX_SOURCE_WORDS", "MAX_SOURCE_WORDS"
        ),
    )
    max_input_tokens: int = Field(
        default=700,
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_MAX_INPUT_TOKENS", "MAX_INPUT_TOKENS"
        ),
    )
    max_new_tokens: int = Field(
        default=120,
        validation_alias=AliasChoices("SOLIDARIAN_AI_MAX_NEW_TOKENS", "MAX_NEW_TOKENS"),
    )
    use_4bit_quantization: bool = Field(
        default=True,
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_USE_4BIT_QUANTIZATION",
            "USE_4BIT_QUANTIZATION",
        ),
    )
    auto_create_schema: bool = Field(
        default=True,
        validation_alias=AliasChoices(
            "SOLIDARIAN_AI_AUTO_CREATE_SCHEMA", "AUTO_CREATE_SCHEMA"
        ),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
