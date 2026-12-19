from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_env_file() -> str:
    cwd = Path.cwd()
    for directory in (cwd, *cwd.parents):
        candidate = directory / ".env"
        if candidate.is_file():
            return str(candidate)
    return ".env"


class Settings(BaseSettings):
    database_url: str = Field(
        validation_alias=AliasChoices(
            "PRODUCTS_DATABASE_URL",
            "DATABASE_URL"
        )
    )

    model_config = SettingsConfigDict(
        env_file=_find_env_file(),
        extra="ignore"
    )


settings = Settings()
