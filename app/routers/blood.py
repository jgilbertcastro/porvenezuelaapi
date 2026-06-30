"""
POST /api/blood        — crear solicitud de donación de sangre
GET  /api/blood        — listar solicitudes activas (filtrable)
GET  /api/blood/{id}   — detalle
POST /api/blood/{id}/fulfill — marcar como cubierta
"""
import math
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from ..config import settings
from ..crud import (
    create_blood_request,
    fulfill_blood_request,
    get_blood_request_by_id,
    get_blood_requests,
)
from ..database import get_db
from ..limiter import limiter
from ..models import BloodType, BloodUrgency
from ..schemas import BloodListResponse, BloodRequestCard, BloodRequestCreate, BloodRequestDetail

router = APIRouter(prefix="/api/blood", tags=["blood"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BloodRequestCard,
    summary="Crear solicitud de donación de sangre",
)
@limiter.limit(f"{settings.rate_limit_report}/minute")
def create_blood(
    request: Request,
    body: BloodRequestCreate,
    db: Session = Depends(get_db),
) -> BloodRequestCard:
    req = create_blood_request(db, body.model_dump())
    return BloodRequestCard.model_validate(req)


@router.get(
    "",
    response_model=BloodListResponse,
    summary="Listar solicitudes activas de donación de sangre",
)
@limiter.limit(f"{settings.rate_limit_read}/minute")
def list_blood(
    request: Request,
    blood_type: BloodType | None = Query(None, description="Filtrar por tipo de sangre"),
    location: str | None = Query(None, description="Filtrar por estado/ciudad"),
    urgency: BloodUrgency | None = Query(None, description="Filtrar por urgencia"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> BloodListResponse:
    items, total = get_blood_requests(
        db,
        blood_type=blood_type,
        location=location,
        urgency=urgency,
        page=page,
        page_size=page_size,
    )
    pages = math.ceil(total / page_size) if total > 0 else 1
    return BloodListResponse(
        items=items,  # type: ignore[arg-type]
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/{req_id}",
    response_model=BloodRequestDetail,
    summary="Detalle de una solicitud de donación",
)
@limiter.limit(f"{settings.rate_limit_read}/minute")
def get_blood_detail(
    request: Request,
    req_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> BloodRequestDetail:
    req = get_blood_request_by_id(db, req_id)
    if not req:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return BloodRequestDetail.model_validate(req)


@router.post(
    "/{req_id}/fulfill",
    response_model=BloodRequestCard,
    summary="Marcar solicitud como cubierta (ya se consiguieron donantes)",
)
@limiter.limit(f"{settings.rate_limit_report}/minute")
def fulfill_blood(
    request: Request,
    req_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> BloodRequestCard:
    req = fulfill_blood_request(db, req_id)
    if not req:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return BloodRequestCard.model_validate(req)
