from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "InfoSec Contract Review"
    environment: str = "development"
    database_url: str = "postgresql+psycopg2://app:app@db:5432/contracts"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
