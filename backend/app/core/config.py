from pydantic_settings import BaseSettings, SettingsConfigDict


DEPLOYED_FRONTEND_ORIGIN_REGEX = (
    r"^https://(?:linklite-frontend(?:-[a-z0-9-]+)?-siva-5edc|linklite-frontend)\.vercel\.app$"
)


class Settings(BaseSettings):
    app_env: str = "development"
    app_secret_key: str = "replace-this-with-a-long-random-secret"
    database_url: str = "sqlite:///./linklite.db"
    redis_url: str = "redis://localhost:6379/0"
    public_base_url: str = "http://localhost:8000"
    access_token_expire_minutes: int = 30
    cors_origins: str = "http://localhost:5173"
    cache_ttl_seconds: int = 300

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
        return origins

    @property
    def cors_origin_regex(self) -> str:
        return DEPLOYED_FRONTEND_ORIGIN_REGEX


settings = Settings()
