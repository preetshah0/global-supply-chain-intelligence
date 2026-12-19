from typing import Annotated, Optional
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from datetime import datetime


class OrganizationBase(BaseModel):
    company_name: Annotated[str, Field(max_length=255)]
    industry: Annotated[str, Field(max_length=100)]
    country: Annotated[str, Field(max_length=100)]
    state: Annotated[str, Field(max_length=100)]
    city: Annotated[str, Field(max_length=100)]
    postal_code: Annotated[Optional[str], Field(max_length=20)] = None
    currency: Annotated[str, Field(max_length=5)] = "USD"


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    company_name: Annotated[Optional[str], Field(max_length=255)] = None
    industry: Annotated[Optional[str], Field(max_length=100)] = None
    country: Annotated[Optional[str], Field(max_length=100)] = None
    state: Annotated[Optional[str], Field(max_length=100)] = None
    city: Annotated[Optional[str], Field(max_length=100)] = None
    postal_code: Annotated[Optional[str], Field(max_length=20)] = None
    currency: Annotated[Optional[str], Field(max_length=5)] = None


class AdminOrganizationListItem(BaseModel):
    id: str
    name: Optional[str] = None
    email: EmailStr
    company_name: str
    industry: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminOrganizationInfo(BaseModel):
    id: str
    company_name: str
    industry: str
    country: str
    state: str
    city: str
    postal_code: Optional[str] = None
    currency: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminOrganizationDetailResponse(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    is_active: bool
    organization_id: str
    created_at: datetime
    updated_at: datetime
    organization: AdminOrganizationInfo

    model_config = ConfigDict(from_attributes=True)
