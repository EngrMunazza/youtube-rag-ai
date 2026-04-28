from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # API Keys & URLs
    SUPABASE_URL: str
    SUPABASE_KEY: str
    GROQ_API_KEY: str
    PINECONE_API_KEY: str
    PINECONE_INDEX_NAME: str
    
    # Model Configuration
    EMBED_MODEL_NAME: str = "all-MiniLM-L6-v2"
    LLM_MODEL: str = "llama3-8b-8192"

    class Config:
        # This tells pydantic where to find the .env file
        env_file = os.path.join(os.getcwd(), "config", ".env")

@lru_cache()
def get_settings():
    return Settings()
