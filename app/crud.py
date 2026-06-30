import uuid

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from .models import BloodDonationRequest, BloodStatus, BloodType, BloodUrgency, Shelter, ShelterStatus


def create_blood_request(db: Session, data: dict) -> BloodDonationRequest:
    req = BloodDonationRequest(**data)
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


def get_blood_request_by_id(db: Session, req_id: uuid.UUID) -> BloodDonationRequest | None:
    return db.get(BloodDonationRequest, req_id)


def get_blood_requests(
    db: Session,
    blood_type: BloodType | None = None,
    location: str | None = None,
    urgency: BloodUrgency | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[BloodDonationRequest], int]:
    stmt = select(BloodDonationRequest).where(
        BloodDonationRequest.status == BloodStatus.active
    )
    if blood_type:
        stmt = stmt.where(BloodDonationRequest.blood_type == blood_type)
    if location:
        stmt = stmt.where(BloodDonationRequest.location.ilike(f"%{location}%"))
    if urgency:
        stmt = stmt.where(BloodDonationRequest.urgency == urgency)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total: int = db.scalar(count_stmt) or 0

    urgency_case = case(
        (BloodDonationRequest.urgency == BloodUrgency.critical, 0),
        (BloodDonationRequest.urgency == BloodUrgency.urgent, 1),
        else_=2,
    )
    offset = (page - 1) * page_size
    stmt = stmt.order_by(urgency_case, BloodDonationRequest.created_at.desc()).offset(offset).limit(page_size)
    return list(db.scalars(stmt).all()), total


def fulfill_blood_request(db: Session, req_id: uuid.UUID) -> BloodDonationRequest | None:
    req = db.get(BloodDonationRequest, req_id)
    if not req:
        return None
    req.status = BloodStatus.fulfilled
    db.commit()
    db.refresh(req)
    return req


# ---------------------------------------------------------------------------
# Shelters CRUD
# ---------------------------------------------------------------------------
def create_shelter(db: Session, data: dict) -> Shelter:
    shelter = Shelter(**data)
    db.add(shelter)
    db.commit()
    db.refresh(shelter)
    return shelter


def get_shelter_by_id(db: Session, shelter_id: uuid.UUID) -> Shelter | None:
    return db.get(Shelter, shelter_id)


def get_shelters(
    db: Session,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Shelter], int]:
    stmt = select(Shelter).where(Shelter.status != ShelterStatus.closed)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total: int = db.scalar(count_stmt) or 0
    offset = (page - 1) * page_size
    stmt = stmt.order_by(Shelter.available_spots.desc(), Shelter.created_at.desc()).offset(offset).limit(page_size)
    return list(db.scalars(stmt).all()), total
