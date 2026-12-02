"""Endpoints del API."""

from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.prediction import HouseFeatures, PredictionResponse
from app.schemas.saludo import SaludoRequest, SaludoResponse
from app.services.model import get_model

router = APIRouter()


@router.get("/health", tags=["estado"])
def health():
    """Estado del servicio."""
    return {"status": "ok", "version": settings.app_version}


@router.post("/saludar", response_model=SaludoResponse, tags=["ejemplo"])
def saludar(payload: SaludoRequest):
    """Endpoint de ejemplo: recibe un nombre en el body y devuelve un saludo."""
    return SaludoResponse(mensaje=f"Hola {payload.name}")


@router.post("/predict_one_row", response_model=PredictionResponse, tags=["predicción"])
def predict_one_row(house: HouseFeatures):
    """Predice el SalePrice de una vivienda a partir de una fila cruda del dataset."""
    requested_at = datetime.now(timezone.utc)
    prediction = get_model().predict_one(house.to_row())
    return PredictionResponse(prediction=prediction, timestamp=requested_at)
