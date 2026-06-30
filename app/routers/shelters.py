import math
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from ..config import settings
from ..crud import create_shelter, get_shelter_by_id, get_shelters
from ..database import get_db
from ..limiter import limiter
from ..schemas import ShelterCard, ShelterCreate, ShelterDetail, ShelterListResponse

router = APIRouter(prefix="/api/shelters", tags=["shelters"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ShelterCard)
@limiter.limit(f"{settings.rate_limit_report}/minute")
def create_shelter_endpoint(
    request: Request,
    body: ShelterCreate,
    db: Session = Depends(get_db),
) -> ShelterCard:
    shelter = create_shelter(db, body.model_dump())
    return ShelterCard.model_validate(shelter)


@router.get("", response_model=ShelterListResponse)
@limiter.limit(f"{settings.rate_limit_read}/minute")
def list_shelters(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> ShelterListResponse:
    items, total = get_shelters(db, page=page, page_size=page_size)
    pages = math.ceil(total / page_size) if total > 0 else 1
    return ShelterListResponse(items=items, total=total, page=page, page_size=page_size, pages=pages)  # type: ignore[arg-type]


@router.get("/{shelter_id}", response_model=ShelterDetail)
@limiter.limit(f"{settings.rate_limit_read}/minute")
def get_shelter_endpoint(
    request: Request,
    shelter_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ShelterDetail:
    shelter = get_shelter_by_id(db, shelter_id)
    if not shelter:
        raise HTTPException(status_code=404, detail="Refugio no encontrado")
    return ShelterDetail.model_validate(shelter)
