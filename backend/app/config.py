from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database. Swap DATABASE_URL to the main project's Postgres connection string
    # when this module is plugged into the existing backend.
    database_url: str = "sqlite:///./ai_interview.db"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    ollama_request_timeout_seconds: float = 120.0

    # CORS
    cors_allow_origins: str = "http://localhost:3000"

    # App
    log_level: str = "INFO"
    default_interview_duration_minutes: int = 30
    max_questions_per_interview: int = 20

    # Phase 2: voice
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    piper_voice_model_path: str = "./voices/en_US-lessac-medium.onnx"
    piper_sample_rate: int = 22050

    # Phase 3: coding interviews
    judge0_base_url: str = "http://localhost:2358"
    judge0_api_key: str = ""
    judge0_api_host: str = ""
    judge0_request_timeout_seconds: float = 20.0
    judge0_max_concurrent_submissions: int = 4


@lru_cache
def get_settings() -> Settings:
    return Settings()
