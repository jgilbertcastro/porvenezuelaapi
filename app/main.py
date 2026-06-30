import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from .config import CORS_ORIGINS_LIST, settings
from .database import Base, engine
from .limiter import limiter
from .routers import blood, shelters

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)
logger.info("Database tables ensured")

from sqlalchemy import text as _text
try:
    with engine.begin() as _conn:
        _conn.execute(_text(
            "ALTER TABLE blood_donation_requests ADD COLUMN IF NOT EXISTS location_url VARCHAR(500)"
        ))
    logger.info("location_url column ensured")
except Exception as _e:
    logger.warning("Could not run migration: %s", _e)

app = FastAPI(
    title="PorVenezuela API",
    description="API para solicitudes de donación de sangre en Venezuela",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS_LIST,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(blood.router)
app.include_router(shelters.router)


@app.get("/api/health", tags=["health"], include_in_schema=False)
def health() -> dict:
    return {"status": "ok", "service": "porvenezuela-api"}


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "detail": "Demasiadas solicitudes. Por favor espera un momento e intenta de nuevo.",
            "retry_after": exc.retry_after if hasattr(exc, "retry_after") else 60,
        },
        headers={"Retry-After": "60"},
    )
