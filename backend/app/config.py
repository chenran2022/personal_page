from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://personal:123123@db:5432/personal_page"
    admin_username: str = "admin"
    admin_password: str = "change-me"
    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_hours: int = 12
    cors_origins: str = "http://localhost:5173,http://localhost:8080"
    upload_dir: str = "uploads"
    max_upload_mb: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings()
