from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    MINIO_ENDPOINT: str = "uniget-minio:9000"
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_BUCKET: str = "university-media"
    MINIO_PUBLIC_URL: str = "http://localhost:9000"

    REDIS_URL: str = "redis://queue-redis:6379/0"
    OUTBOX_BATCH_SIZE: int = 100
    OUTBOX_IDLE_SEC: float = 1.0
    OUTBOX_RETENTION_DAYS: int = 7

    CACHE_REDIS_URL: str = "redis://queue-redis:6379/1"
    CACHE_TTL_SECONDS: int = 300

    BLOCKED_USERS_KEY: str = "auth:blocked_users"

    DEBUG: bool = False
    SERVICE_NAME: str = "universities-service"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
