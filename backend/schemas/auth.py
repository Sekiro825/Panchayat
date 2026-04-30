from pydantic import BaseModel, constr

class OTPSendRequest(BaseModel):
    phone: constr(regex=r"^\+91[0-9]{10}$") | str # Simplified for prototyping, but expects Indian +91 format

class OTPVerifyRequest(BaseModel):
    phone: str
    token: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
