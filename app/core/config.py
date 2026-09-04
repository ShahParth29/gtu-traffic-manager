from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "GTU Traffic Manager"
    RATE_LIMIT_PER_MINUTE: int = 5
    CACHE_TTL_SECONDS: int = 600        # 10 minutes
    MAX_QUEUE_SIZE: int = 1000
    MAX_CONCURRENT_FETCHES: int = 50
    GTU_BASE_URL: str = "https://www.gtu.ac.in"
    DEBUG: bool = True
    CIRCUIT_BREAKER_THRESHOLD: int = 5
    CIRCUIT_BREAKER_COOLDOWN: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
