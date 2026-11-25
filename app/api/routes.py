"""Endpoints del API."""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health", tags=["estado"])
def health():
    """Estado del servicio."""
    return {"status": "ok", "version": settings.app_version}


# Los endpoints de predicción (/predict) se agregan al integrar el modelo exportado en models/.
