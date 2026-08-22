from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    # Database
    DATABASE_URL: str

    # LLM 
    LLM_PROVIDER: str 
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str 
    OLLAMA_BASE_URL: str  = "http://localhost:11434/v1"
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    # Memory Tuning 
    SUMMARY_THRESHOLD: int 
    MAX_RECENT_TOKENS: int
    KEEP_RECENT_COUNT: int 

    # Rate limit
    RATE_LIMIT_RPM: int 

    # Guardrails 
    MAX_MESSAGE_LENGTH: int

    # RAG
    EMBED_MODEL: str = "BAAI/bge-m3"
    TOP_K: int = 6
    SIMILARITY_THRESHOLD: float = 0.3

    # Ingest (Google Drive)
    GDRIVE_FOLDER_ID: str = ""
    GDRIVE_CREDENTIALS_PATH: str = "secrets/gcp-service-account.json"

    model_config = {
        "env_file" : ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }

@lru_cache()
def get_settings() -> Settings: 
    return Settings()

settings = get_settings()