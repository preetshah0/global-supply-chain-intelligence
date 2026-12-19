from typing import Annotated, Optional
from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    email: Annotated[EmailStr, Field(max_length=255)]
    name: Annotated[str, Field(max_length=255)]
    phone_number: Annotated[str, Field(max_length=15)]
    address: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Annotated[Optional[EmailStr], Field(max_length=255)] = None
    name: Annotated[Optional[str], Field(max_length=255)] = None
    phone_number: Annotated[
        Optional[str], Field(max_length=15, pattern=r"^\+?[1-9]\d{6,14}$")
    ] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None



class AuthUserResponse(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    role: str
    organization_id: Optional[str] = None


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUserResponse


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LogoutRequest(BaseModel):
    refresh_token: str
