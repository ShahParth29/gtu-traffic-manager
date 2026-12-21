from typing import Optional
from pydantic import model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "GTU Traffic Manager"
    RATE_LIMIT_MAX_REQUESTS: Optional[int] = None
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    RATE_LIMIT_PER_MINUTE: int = 5
    RATE_LIMIT_ENABLED: bool = True
    TRUST_PROXY: bool = False
    CACHE_TTL_SECONDS: int = 600        # 10 minutes
    MAX_QUEUE_SIZE: int = 1000
    MAX_CONCURRENT_FETCHES: int = 50
    GTU_BASE_URL: str = "https://www.gtu.ac.in"
    DEBUG: bool = True
    CIRCUIT_BREAKER_THRESHOLD: int = 5
    CIRCUIT_BREAKER_COOLDOWN: int = 60
    CORS_ORIGINS: str = "*"

    @model_validator(mode="after")
    def _resolve_rate_limit_defaults(self) -> "Settings":
        # Support legacy RATE_LIMIT_PER_MINUTE when RATE_LIMIT_MAX_REQUESTS is not explicitly set
        if self.RATE_LIMIT_MAX_REQUESTS is None:
            self.RATE_LIMIT_MAX_REQUESTS = self.RATE_LIMIT_PER_MINUTE
        if self.RATE_LIMIT_MAX_REQUESTS < 1:
            raise ValueError("RATE_LIMIT_MAX_REQUESTS must be >= 1")
        if self.RATE_LIMIT_WINDOW_SECONDS < 1:
            raise ValueError("RATE_LIMIT_WINDOW_SECONDS must be >= 1")
        return self

    def cors_origins_list(self) -> list[str]:
        raw = (self.CORS_ORIGINS or "*").strip()
        if raw == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    class Config:
        env_file = ".env"


settings = Settings()
