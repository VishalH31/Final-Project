import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Counterfeit Pesticide Detection Platform"
    app_version: str = "0.1.0"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./cpd_registry.db")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    cv_service_url: str = os.getenv("CV_SERVICE_URL", "http://localhost:8001")
    minio_endpoint: str = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    minio_use_ssl: bool = False
    storage_dir: str = os.getenv("STORAGE_DIR", "./uploads")
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Decision Engine Thresholds
    t_high: float = 0.75
    t_low: float = 0.45

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
