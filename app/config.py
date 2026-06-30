from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://porvenezuela:porvenezuela@db:5432/porvenezuela"
    cors_origins: str = "http://localhost:3000"
    rate_limit_report: int = 5
    rate_limit_read: int = 120


settings = Settings()

CORS_ORIGINS_LIST: list[str] = [o.strip() for o in settings.cors_origins.split(",")]
