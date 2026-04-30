import os
from supabase import create_client, Client
from functools import lru_cache
from core.config import get_settings

settings = get_settings()

@lru_cache()
def get_supabase() -> Client:
    url: str = settings.SUPABASE_URL
    key: str = settings.SUPABASE_KEY
    return create_client(url, key)
