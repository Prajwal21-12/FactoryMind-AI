from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "FactoryMind AI"
    environment: str = "development"
    database_path: str = "data/factorymind.db"
    simulation_interval: float = 1.0
    simulation_seed: int = 42
    llm_provider: str = "offline"
    nvidia_api_key: str = ""
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_model: str = ""
    embedding_provider: str = "local"
    embedding_model: str = ""
    approval_timeout_seconds: int = 300
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [v.strip() for v in self.cors_origins.split(",") if v.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
