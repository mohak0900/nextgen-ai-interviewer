from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "AI Interview Assistant"
    ENV: Literal["dev", "staging", "prod"] = "dev"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    LLM_PROVIDER: Literal["groq", "openai"] = "groq"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile" #GPT OSS 120B
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_RETRIES: int = 3
    LLM_REQUEST_TIMEOUT: int = 60
    LLM_MAX_TOKENS_QUESTION: int = 500
    LLM_MAX_TOKENS_EVAL: int = 400
    LLM_MAX_TOKENS_REPORT: int = 500

    EMBEDDING_PROVIDER: Literal["huggingface", "openai"] = "huggingface"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    CHROMA_PERSIST_DIR: str = "./data/chroma"
    CHROMA_COLLECTION_RESUME: str = "resume_chunks"
    CHROMA_COLLECTION_JD: str = "job_description_chunks"
    CHROMA_COLLECTION_COMPANY_KB: str = "company_knowledge_base"
    RETRIEVER_TOP_K: int = 3

    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 120

    DATABASE_URL: str = "postgresql+psycopg2://interview_user:interview_pass@postgres:5432/interview_db"

    WHISPER_MODEL_SIZE: str = "small"
    WHISPER_DEVICE: Literal["cpu", "cuda"] = "cpu"
    WHISPER_COMPUTE_TYPE: str = "int8"
    PIPER_EXECUTABLE: str = "piper"
    PIPER_VOICE_MODEL: str = "en_US-amy-medium"
    MEDIA_DIR: str = "./data/audio"

    UPLOAD_DIR: str = "./data/uploads"
    AUDIO_DIR: str = "./data/audio"
    MAX_UPLOAD_MB: int = 15

    MAX_QUESTIONS_PER_ROUND: int = 8
    FOLLOWUP_PROBABILITY_THRESHOLD: float = 0.6


@lru_cache
def get_settings() -> Settings:
    return Settings()
