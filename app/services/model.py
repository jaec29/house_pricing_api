"""Carga del modelo exportado y predicción de SalePrice."""

import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from app.core.config import settings


class PricingModel:
    """Pipeline exportado + columnas que usa. Predice en dólares (revierte log1p)."""

    def __init__(self, pipeline, metadata):
        self.pipeline = pipeline
        self.metadata = metadata
        self.features = metadata["features"]
        self.categorical = set(metadata["categorical_features"])

    def predict_many(self, rows: list[dict]) -> list[float]:
        frame = pd.DataFrame(rows)
        missing = set(self.features) - set(frame.columns)
        if missing:
            raise ValueError(f"Faltan columnas requeridas por el modelo: {sorted(missing)}")
        # El pipeline filtra las columnas del modelo. Si una columna llega toda en null
        # queda como object, así que se fijan los tipos que tenía en el entrenamiento.
        X = frame[self.features].astype(
            {col: ("str" if col in self.categorical else "float64") for col in self.features}
        )
        return np.expm1(self.pipeline.predict(X)).tolist()

    def predict_one(self, row: dict) -> float:
        return self.predict_many([row])[0]


@lru_cache
def get_model() -> PricingModel:
    pipeline = joblib.load(settings.model_dir / "model.joblib")
    metadata = json.loads((settings.model_dir / "model_metadata.json").read_text(encoding="utf-8"))
    return PricingModel(pipeline, metadata)
