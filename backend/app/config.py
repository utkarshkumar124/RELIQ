from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    environment: str = "development"
    log_level: str = "INFO"
    
    database_url: str = "sqlite:///./reliq.db"
    
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    gemini_model_name: str = "gemini-3.6-flash"
    groq_api_key: Optional[str] = None
    groq_model_name: str = "gemma2-9b-it"
    default_evaluator_model: str = "gpt-4o-mini"
    
    lm_studio_base_url: str = "http://127.0.0.1:1234/v1"
    local_model_name: str = "google/gemma-4-e4b"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
