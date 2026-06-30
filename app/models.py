import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class BloodType(str, enum.Enum):
    a_pos = "A+"
    a_neg = "A-"
    b_pos = "B+"
    b_neg = "B-"
    ab_pos = "AB+"
    ab_neg = "AB-"
    o_pos = "O+"
    o_neg = "O-"


class BloodUrgency(str, enum.Enum):
    normal = "normal"
    urgent = "urgent"
    critical = "critical"


class BloodStatus(str, enum.Enum):
    active = "active"
    fulfilled = "fulfilled"
    expired = "expired"


class BloodDonationRequest(Base):
    __tablename__ = "blood_donation_requests"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    patient_name: Mapped[str] = mapped_column(String(200), nullable=False)
    blood_type: Mapped[BloodType] = mapped_column(Enum(BloodType), nullable=False, index=True)
    units_needed: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    hospital: Mapped[str] = mapped_column(String(300), nullable=False)
    location: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    contact_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    location_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    urgency: Mapped[BloodUrgency] = mapped_column(
        Enum(BloodUrgency), nullable=False, default=BloodUrgency.normal, index=True
    )
    status: Mapped[BloodStatus] = mapped_column(
        Enum(BloodStatus), nullable=False, default=BloodStatus.active, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("ix_blood_status_urgency", "status", "urgency"),
        Index("ix_blood_status_created", "status", "created_at"),
    )


class ShelterStatus(str, enum.Enum):
    active = "active"
    full = "full"
    closed = "closed"


class Shelter(Base):
    __tablename__ = "shelters"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    location_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    available_spots: Mapped[int] = mapped_column(Integer, nullable=False)
    contact_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ShelterStatus] = mapped_column(
        Enum(ShelterStatus), nullable=False, default=ShelterStatus.active, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("ix_shelters_status_created", "status", "created_at"),
    )
