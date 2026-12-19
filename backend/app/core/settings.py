from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "GSCIMS"
    APP_ENV: str = "local"
    APP_DEBUG: bool = True
    DATABASE_URL: str
    SECRET_KEY: str
    REFRESH_TOKEN_SECRET_KEY: str | None = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    APP_URL: str 

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    ) 

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()


    # REDIS_URL: str
    # FRONT_END_URL: str