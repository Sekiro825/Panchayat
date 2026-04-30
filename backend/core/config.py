from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "Panchayat API"
    VERSION: str = "2.1.0"
    API_V1_STR: str = "/api"

    SUPABASE_URL: str
    SUPABASE_KEY: str # Service role or anon key depending on access pattern
    SUPABASE_JWT_SECRET: str
    AUTH_BYPASS_OTP: bool = False
    
    # LLM Provider Configuration (default: "local" = free hash-based embeddings)
    # Options: "local", "openai", "gemini", "openrouter"
    LLM_PROVIDER: str = "local"
    
    # OpenAI settings
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL_NAME: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Gemini API settings (https://makersuite.google.com/app/apikeys)
    GEMINI_API_KEY: str = ""
    GEMINI_EMBEDDING_MODEL: str = "embedding-001"
    GEMINI_LLM_MODEL: str = "gemini-1.5-flash"
    
    # OpenRouter settings (https://openrouter.ai/keys)
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "google/gemini-1.5-flash:free"  # Free models available

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
