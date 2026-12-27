from typing import Literal
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from sqlalchemy import URL

class Settings(BaseSettings):

    app_name: str = "ScholarGraph AI"
    app_version:str = "0.1.0"
    environment: Literal["development", "production", "testing"] = "development"
    debug: bool = False
    host:str = "127.0.0.1"
    port:int = Field(default=8000, ge=1,le=65535)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    postgres_user:str
    postgres_password:SecretStr
    postgres_db:str
    postgres_host:str
    postgres_port:int
    jwt_secret_key: SecretStr = Field(min_length=32)

    access_token_expire_minutes: int = Field(
        default=30,
        ge=1,
        le=120
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()