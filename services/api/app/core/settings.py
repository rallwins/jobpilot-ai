"""Environment-based application settings."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="JobPilot AI", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_timezone: str = Field(default="Asia/Kolkata", alias="APP_TIMEZONE")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_public_url: str = Field(default="http://localhost:8000", alias="API_PUBLIC_URL")
    cors_origins: str = Field(
        default="http://localhost:3000",
        alias="CORS_ORIGINS",
    )

    supabase_url: str = Field(default="", alias="SUPABASE_URL")
    supabase_anon_key: str = Field(default="", alias="SUPABASE_ANON_KEY")
    supabase_service_role_key: str = Field(default="", alias="SUPABASE_SERVICE_ROLE_KEY")
    supabase_jwt_secret: str = Field(default="", alias="SUPABASE_JWT_SECRET")

    cron_secret: str = Field(default="", alias="CRON_SECRET")

    greenhouse_board_tokens: str = Field(default="", alias="GREENHOUSE_BOARD_TOKENS")
    lever_company_slugs: str = Field(default="", alias="LEVER_COMPANY_SLUGS")
    ashby_board_names: str = Field(default="", alias="ASHBY_BOARD_NAMES")
    remote_board_feeds: str = Field(default="", alias="REMOTE_BOARD_FEEDS")

    indeed_publisher_id: str = Field(default="", alias="INDEED_PUBLISHER_ID")
    indeed_api_key: str = Field(default="", alias="INDEED_API_KEY")

    linkedin_api_client_id: str = Field(default="", alias="LINKEDIN_API_CLIENT_ID")
    linkedin_api_client_secret: str = Field(default="", alias="LINKEDIN_API_CLIENT_SECRET")

    naukri_api_key: str = Field(default="", alias="NAUKRI_API_KEY")
    naukri_api_base_url: str = Field(default="", alias="NAUKRI_API_BASE_URL")

    default_freshness_hours: int = Field(default=48, alias="DEFAULT_FRESHNESS_HOURS")
    api_rate_limit_per_minute: int = Field(default=60, alias="API_RATE_LIMIT_PER_MINUTE")

    llm_provider: str = Field(default="mock", alias="LLM_PROVIDER")
    embedding_provider: str = Field(default="mock", alias="EMBEDDING_PROVIDER")
    resend_api_key: str = Field(default="", alias="RESEND_API_KEY")
    resend_from_email: str = Field(default="", alias="RESEND_FROM_EMAIL")
    digest_to_email: str = Field(default="", alias="DIGEST_TO_EMAIL")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def greenhouse_tokens(self) -> list[str]:
        return _csv(self.greenhouse_board_tokens)

    @property
    def lever_slugs(self) -> list[str]:
        return _csv(self.lever_company_slugs)

    @property
    def ashby_boards(self) -> list[str]:
        return _csv(self.ashby_board_names)

    @property
    def remote_feeds(self) -> list[str]:
        return _csv(self.remote_board_feeds)

    @property
    def db_configured(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_role_key)


def _csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
