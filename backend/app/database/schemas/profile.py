from datetime import datetime
from typing import Annotated, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, Field
from backend.app.database.schemas.organization import OrganizationUpdate


class OrganizationProfile(BaseModel):
    id: str
    company_name: str
    industry: str
    country: str
    state: str
    city: str
    postal_code: Optional[str] = None
    currency: str

    model_config = ConfigDict(from_attributes=True)


class UserProfileResponse(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    organization: OrganizationProfile

    model_config = ConfigDict(from_attributes=True)

class AdminProfileResponse(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)




class BaseProfileUpdateRequest(BaseModel):
    email: Optional[EmailStr] = None
    name: Annotated[Optional[str], Field(max_length=255)] = None
    phone_number: Annotated[
        Optional[str], Field(max_length=15, pattern=r"^\+?[1-9]\d{6,14}$")
    ] = None
    address: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None


class AdminProfileUpdateRequest(BaseProfileUpdateRequest):
    pass


class UserProfileUpdateRequest(BaseProfileUpdateRequest):
    organization: Optional[OrganizationUpdate] = None

