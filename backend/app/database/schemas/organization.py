from typing import Annotated, Optional
from pydantic import BaseModel, Field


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
