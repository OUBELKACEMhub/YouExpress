from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "YouExpress API"
    debug: bool = False
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/youexpress"
    log_level: str = "INFO"
    chatbot_api_url: str = "http://host.docker.internal:8001/v1/chat/completions"
    chatbot_api_key: SecretStr | None = None
    chatbot_model: str = "youexpress-lora"
    chatbot_timeout_seconds: float = Field(default=90.0, gt=0, le=600)
    chatbot_max_new_tokens: int = Field(default=256, ge=1, le=2048)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()