from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://tender:tender@localhost:5432/tender_db"
    redis_url: str = "redis://localhost:6379/0"
    status_change_queue: str = "tender:status_changes"


settings = Settings()
