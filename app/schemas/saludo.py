"""Esquemas del endpoint de ejemplo /saludar."""

from pydantic import BaseModel


class SaludoRequest(BaseModel):
    name: str


class SaludoResponse(BaseModel):
    mensaje: str
