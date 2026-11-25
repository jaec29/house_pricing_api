"""Configuración del API, sobrescribible con variables de entorno."""

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    app_name: str = "House Pricing API"
    app_version: str = "0.1.0"
    model_dir: Path = field(default_factory=lambda: Path(os.getenv("MODEL_DIR", BASE_DIR / "models")))


settings = Settings()
