from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Mooring Operations API"
    app_version: str = "1.0.0"
    debug: bool = False
    api_prefix: str = "/api/v1"
    forecast_days: int = 7
    history_hours: int = 24

    class Config:
        env_file = ".env"

settings = Settings()
