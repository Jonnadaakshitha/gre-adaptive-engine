from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "gre_adaptive_engine"
    openai_api_key: str = "dummy"
    groq_api_key: str = ""
    openai_model: str = "llama3-70b-8192"
    irt_learning_rate: float = 0.5
    irt_theta_init: float = 0.5
    irt_theta_min: float = -3.0
    irt_theta_max: float = 3.0
    irt_session_length: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
