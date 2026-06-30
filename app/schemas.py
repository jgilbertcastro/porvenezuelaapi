import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from .models import BloodStatus, BloodType, BloodUrgency, ShelterStatus


class BloodRequestCreate(BaseModel):
    patient_name: str = Field(..., min_length=2, max_length=200)
    blood_type: BloodType
    units_needed: int = Field(1, ge=1, le=20)
    hospital: str = Field(..., min_length=2, max_length=300)
    location: str = Field(..., min_length=2, max_length=300)
    contact_name: str = Field(..., min_length=2, max_length=200)
    contact_phone: str = Field(..., min_length=5, max_length=200)
    description: str | None = Field(None, max_length=2000)
    location_url: str | None = Field(None, max_length=500)
    urgency: BloodUrgency = BloodUrgency.normal

    @field_validator("patient_name", "hospital", "location", mode="before")
    @classmethod
    def strip(cls, v: str) -> str:
        return v.strip()


class BloodRequestCard(BaseModel):
    id: uuid.UUID
    patient_name: str
    blood_type: BloodType
    units_needed: int
    hospital: str
    location: str
    location_url: str | None
    contact_name: str
    contact_phone: str
    urgency: BloodUrgency
    status: BloodStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class BloodRequestDetail(BloodRequestCard):
    description: str | None
    updated_at: datetime


class BloodListResponse(BaseModel):
    items: list[BloodRequestCard]
    total: int
    page: int
    page_size: int
    pages: int


# ---------------------------------------------------------------------------
# Refugios
# ---------------------------------------------------------------------------
class ShelterCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    address: str = Field(..., min_length=2, max_length=300)
    location_url: str | None = Field(None, max_length=500)
    capacity: int = Field(..., ge=1, le=10000)
    available_spots: int = Field(..., ge=0, le=10000)
    contact_name: str = Field(..., min_length=2, max_length=200)
    contact_phone: str = Field(..., min_length=5, max_length=200)
    description: str | None = Field(None, max_length=2000)

    @field_validator("name", "address", mode="before")
    @classmethod
    def strip(cls, v: str) -> str:
        return v.strip()


class ShelterCard(BaseModel):
    id: uuid.UUID
    name: str
    address: str
    location_url: str | None
    capacity: int
    available_spots: int
    contact_name: str
    contact_phone: str
    status: ShelterStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class ShelterDetail(ShelterCard):
    description: str | None
    updated_at: datetime


class ShelterListResponse(BaseModel):
    items: list[ShelterCard]
    total: int
    page: int
    page_size: int
    pages: int
