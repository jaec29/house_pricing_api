"""Punto de entrada del API de predicción de SalePrice."""

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Predicción en línea del precio de venta de viviendas (House Prices).",
)

app.include_router(router)
