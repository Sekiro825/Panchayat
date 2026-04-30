from fastapi import APIRouter
from core.config import get_settings
from core.db import get_supabase

router = APIRouter()

@router.get("/health")
async def health_check():
    settings = get_settings()
    return {"status": "ok", "version": settings.VERSION}

@router.get("/health/db")
async def health_db_check():
    db = get_supabase()
    # Simple query to test DB
    try:
        res = db.table("societies").select("id").limit(1).execute()
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
