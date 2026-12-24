from functools import lru_cache

from pydantic import ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# .env.example 中的示例占位符，启动时必须拒绝，避免带着示例值直接上线
PLACEHOLDER_VALUES = {
    "change-me",
    "replace-with-a-long-random-string",
    "dev-secret",
    "dev-secret-change-me",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # 以下四项没有默认值，必须由环境变量或 .env 提供，真实值不要写进代码
    database_url: str
    admin_username: str
    admin_password: str
    jwt_secret: str

    jwt_expire_hours: int = 12
    cors_origins: str = "http://localhost:5173,http://localhost:8080"
    upload_dir: str = "uploads"
    max_upload_mb: int = 5

    @field_validator("database_url", "admin_username", "admin_password", "jwt_secret")
    @classmethod
    def reject_blank_or_placeholder(cls, value: str, info: ValidationInfo) -> str:
        cleaned = value.strip()
        lowered = cleaned.lower()
        is_placeholder = lowered in PLACEHOLDER_VALUES or any(
            placeholder in lowered for placeholder in ("change-me", "replace-with-a-long-random-string")
        )
        if not cleaned or is_placeholder:
            raise ValueError(
                f"{info.field_name} 未配置真实值，请在未提交的 .env 中填写（不要使用示例占位符）"
            )
        return cleaned


@lru_cache
def get_settings() -> Settings:
    return Settings()
