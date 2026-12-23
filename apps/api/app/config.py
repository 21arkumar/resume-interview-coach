from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    database_url: str
    
    llm_base_url: str = "http://localhost:11434"
    llm_api_key: str = "ollama"  # Ollama ignores it
    llm_model: str = "coach-llm"


settings = Settings()