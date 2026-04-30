from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

# ===== SOCIETY SCHEMAS =====

class CreateSocietyRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    address: Optional[str] = None
    city: str = Field(default="Mumbai")
    pincode: Optional[str] = None
    total_flats: Optional[int] = None

class SocietyResponse(BaseModel):
    id: UUID
    name: str
    address: Optional[str]
    city: str
    pincode: Optional[str]
    total_flats: Optional[int]
    society_code: str
    subscription_tier: str
    subscription_valid_until: Optional[datetime]
    is_active: bool
    onboarded_at: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

class UpdateSocietyRequest(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    pincode: Optional[str] = None
    total_flats: Optional[int] = None
    subscription_tier: Optional[str] = None
    is_active: Optional[bool] = None
