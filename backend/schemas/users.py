from pydantic import BaseModel, Field, constr
from typing import Optional
from datetime import datetime
from uuid import UUID

# ===== USER SCHEMAS =====

class JoinSocietyRequest(BaseModel):
    phone: str = Field(..., description="Phone number with country code")
    society_code: str = Field(..., min_length=6, max_length=6)
    flat_number: str = Field(..., min_length=1, max_length=50)
    name: Optional[str] = None

class UserResponse(BaseModel):
    id: UUID
    society_id: UUID
    phone: str
    name: Optional[str]
    flat_number: str
    role: str
    is_approved: bool
    is_active: bool
    preferred_language: str
    joined_at: datetime
    last_active_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class ApproveUserRequest(BaseModel):
    approved: bool = True
    rejection_reason: Optional[str] = None

class UpdateUserRoleRequest(BaseModel):
    role: str = Field(..., description="One of: resident, committee, secretary")

class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    preferred_language: Optional[str] = None

class PendingUserResponse(BaseModel):
    id: UUID
    phone: str
    name: Optional[str]
    flat_number: str
    joined_at: datetime
    
    class Config:
        from_attributes = True


class UserApprovalStatusResponse(BaseModel):
    id: UUID
    is_approved: bool
    is_active: bool
    role: str
    name: Optional[str]
    flat_number: str

    class Config:
        from_attributes = True
