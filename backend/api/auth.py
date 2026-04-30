from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from uuid import uuid4
from core.config import get_settings
from core.db import get_supabase
from supabase import Client

router = APIRouter()

class SendOTPSchema(BaseModel):
    phone: str

class VerifyOTPSchema(BaseModel):
    phone: str
    otp: str

class RefreshTokenSchema(BaseModel):
    refresh_token: str


class AuthSessionResponse(BaseModel):
    access_token: str
    refresh_token: str
    user_id: str
    role: str
    society_id: str | None = None
    society_code: str | None = None
    onboarding_required: bool = False
    auth_bypass: bool = False


def normalize_phone(phone: str) -> str:
    digits = "".join(ch for ch in phone.strip() if ch.isdigit())
    if phone.strip().startswith("+"):
        return "+" + digits
    if len(digits) == 10:
        return f"+91{digits}"
    return phone.strip()


def lookup_society_code(db: Client, society_id: str | None) -> str | None:
    if not society_id:
        return None

    society_lookup = (
        db.table("societies")
        .select("society_code")
        .eq("id", society_id)
        .limit(1)
        .execute()
    )
    society = society_lookup.data[0] if society_lookup.data else None
    return society.get("society_code") if society else None


def resolve_user_context(db: Client, phone: str) -> dict:
    normalized_phone = normalize_phone(phone)
    user_lookup = (
        db.table("users")
        .select("id,society_id,role,is_approved,is_active")
        .eq("phone", normalized_phone)
        .eq("is_active", True)
        .order("joined_at", desc=True)
        .limit(1)
        .execute()
    )
    app_user = user_lookup.data[0] if user_lookup.data else None
    is_onboarded = bool(app_user and app_user.get("is_approved"))
    role = app_user.get("role") if app_user else "resident"

    return {
        "role": role,
        "society_id": app_user.get("society_id") if app_user else None,
        "tenant_user_id": app_user.get("id") if app_user else None,
        "onboarding_required": not is_onboarded,
        "society_code": lookup_society_code(db, app_user.get("society_id") if app_user else None),
    }

@router.post("/send-otp")
async def send_otp(data: SendOTPSchema, db: Client = Depends(get_supabase)):
    try:
        phone = normalize_phone(data.phone)
        settings = get_settings()
        if settings.AUTH_BYPASS_OTP:
            return {"status": "success", "message": "OTP bypass is enabled for testing"}

        # Supabase auth send OTP via SMS (Twilio/MSG91 normally configured in Supabase settings)
        db.auth.sign_in_with_otp({"phone": phone})
        return {"status": "success", "message": "OTP sent successfully", "phone": phone}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/verify-otp")
async def verify_otp(data: VerifyOTPSchema, db: Client = Depends(get_supabase)):
    try:
        phone = normalize_phone(data.phone)
        settings = get_settings()
        if settings.AUTH_BYPASS_OTP:
            user_context = resolve_user_context(db, phone)
            return AuthSessionResponse(
                access_token=f"test-access-{uuid4()}",
                refresh_token=f"test-refresh-{uuid4()}",
                user_id=user_context.get("tenant_user_id") or f"test-user-{uuid4()}",
                role=user_context.get("role") or "resident",
                society_id=user_context.get("society_id"),
                society_code=user_context.get("society_code"),
                onboarding_required=bool(user_context.get("onboarding_required")),
                auth_bypass=True,
            ).model_dump()

        res = db.auth.verify_otp({"phone": phone, "token": data.otp, "type": "sms"})
        if not res.session:
            raise HTTPException(status_code=401, detail="Invalid OTP")
        user_context = resolve_user_context(db, phone)

        return AuthSessionResponse(
            access_token=res.session.access_token,
            refresh_token=res.session.refresh_token,
            user_id=res.user.id,
            role=user_context.get("role") or "resident",
            society_id=user_context.get("society_id"),
            society_code=user_context.get("society_code"),
            onboarding_required=bool(user_context.get("onboarding_required")),
            auth_bypass=False,
        ).model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/refresh")
async def refresh_token(data: RefreshTokenSchema, db: Client = Depends(get_supabase)):
    try:
        res = db.auth.refresh_session(data.refresh_token)
        if not res.session:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
            
        return {
            "access_token": res.session.access_token,
            "refresh_token": res.session.refresh_token
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/logout")
async def logout(db: Client = Depends(get_supabase)):
    try:
        # We need the user's access token to sign out properly
        # For prototype, assuming global sign_out or token-based handled in middleware
        db.auth.sign_out()
        return {"status": "success", "message": "Logged out successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
