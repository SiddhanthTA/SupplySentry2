from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return API process health without requiring a database connection."""
    return {"status": "ok", "service": "supplysentry2-api"}


@router.get("/health/db")
def database_health_check() -> dict[str, str]:
    """Check PostgreSQL connectivity and confirm that PostGIS is available."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT PostGIS_Full_Version()"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection or PostGIS check failed.",
        ) from exc

    return {
        "status": "ok",
        "database": "connected",
        "geospatial_extension": "postgis_available",
    }
