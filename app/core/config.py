from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "HealthcareChatbot"
    ENVIRONMENT: str = "development"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DEBUG: bool = True

    MONGODB_URI: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "healthcare_chatbot"

    LLM_PROVIDER: str = "huggingface"
    HF_TOKEN: str = ""
    PRIMARY_MODEL: str = "mistralai/Mistral-7B-Instruct-v0.3"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    RAG_ENABLED: bool = True
    VECTOR_DB_PATH: str = "./vector_store"
    RAG_TOP_K: int = 3

    MAX_MESSAGE_LENGTH: int = 2000
    REQUEST_TIMEOUT_SECONDS: int = 30
    LLM_TIMEOUT_SECONDS: int = 20

    CORS_ORIGINS: str = "*"

    MAX_CONVERSATION_HISTORY: int = 10

    @property
    def cors_origins_list(self) -> List[str]:
        if self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
