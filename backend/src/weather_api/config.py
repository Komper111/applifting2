from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration, read from the environment or `.env`. Secrets never live in code."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openweather_api_key: SecretStr
    openweather_url: str = "https://api.openweathermap.org/data/2.5/weather"
    openweather_timeout_seconds: float = 5.0
    weather_cache_ttl_seconds: int = 600

    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"
    assistant_max_tool_rounds: int = 5

    admin_token: SecretStr | None = None
    database_path: str = "weather.db"
    cors_origins: list[str] = ["http://localhost:5173"]
