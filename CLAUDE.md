# CLAUDE.md — house_pricing_api

API en FastAPI para servir en línea las predicciones de `SalePrice` (Kaggle House Prices) del modelo champion entrenado en el proyecto hermano `../proyecto_pd` (repo https://github.com/jaec29/proyecto_pd). Proyecto del curso Product Development, Maestría BI.

## Cómo trabajar con el usuario

- Responder en español. Descripciones y documentación directas y profesionales.
- Preguntar antes de asumir cualquier decisión no especificada (el usuario lo pidió explícitamente); no hacer trabajo extra no solicitado.
- Al agregar una librería, añadirla a `requirements.txt` con versión fija.
- Commits con mensaje en español. Push y acciones en GitHub solo cuando el usuario lo pida. `gh` no está instalado: los PR se abren con un enlace prellenado de GitHub (`/compare/main...<rama>?expand=1&title=...&body=...`).

## Relación con proyecto_pd

- `proyecto_pd` entrena los modelos (notebook `3.0-jec-entrenamiento-modelos`) y publica los 3 mejores en un Model Registry de MLflow local (`../proyecto_pd/mlflow.db`, modelo `house-pricing-saleprice`) con aliases que incluyen el nombre del modelo: `champion-<modelo>`, `challenger-1-<modelo>`, `challenger-2-<modelo>` (hoy `champion-gradient-boosting`).
- El modelo registrado es un `sklearn.Pipeline` completo (ingeniería de características con feature-engine + modelo), recibe datos crudos con las 30 columnas de `MODEL_FEATURES` (`../proyecto_pd/pipeline_config.yaml`) y **predice en escala `log1p`**: hay que revertir con `np.expm1` para obtener dólares.
- `../proyecto_pd/proyecto_pd/modeling/predict.py` (`InferencePipeline`) es la referencia del flujo de inferencia: seleccionar `MODEL_FEATURES`, predecir, aplicar `expm1`.
- Entorno de entrenamiento: conda `env_house_pricing_a` (Python 3.11) en `C:\Users\javie\anaconda3\envs\env_house_pricing_a\python.exe`.

## Decisiones tomadas

- Framework: FastAPI + uvicorn, empaquetado con Docker (`python:3.11-slim`, puerto 8000).
- El API es **independiente de MLflow**: el champion se exporta desde el registry de `proyecto_pd` a `models/` y el servicio lo carga desde ahí (ruta configurable con la variable `MODEL_DIR`). La imagen de Docker copia `app/`, `proyecto_pd/` y `models/`.
- La clase custom `proyecto_pd.features.SkewedYeoJohnsonTransformer` (necesaria para deserializar el pipeline) se copió al API en `proyecto_pd/features.py`. Si cambia en `proyecto_pd`, volver a copiarla.
- El modelo exportado (`models/model.joblib`, ~1.2 MB) se versiona en git.
- Entrada de la predicción: una fila cruda con los nombres de columna del CSV (`1stFlrSF`, `2ndFlrSF` y `3SsnPorch` vía alias). Las 30 `MODEL_FEATURES` son obligatorias pero aceptan `null` (el pipeline imputa); el resto es opcional y se ignora. Los "NA" del CSV se envían como `null`.
- Con una sola fila un `null` deja la columna como `object`, por eso el servicio fija los tipos (categóricas `str`, el resto `float64`) con `categorical_features` de los metadatos.
- `requirements.txt` fija scikit-learn 1.9.1, feature-engine 1.9.4, pandas 3.1.0, numpy 2.4.6, scipy 1.17.1 y joblib 1.6.0, iguales al entorno de entrenamiento. Cambiarlas solo junto con un reentrenamiento.

## Estructura

- `app/main.py`: crea la app FastAPI.
- `app/api/routes.py`: endpoints `GET /health`, `POST /saludar` (ejemplo: `{"name"}` → `{"mensaje"}`), `POST /predict_one_row` (fila cruda → `{"prediction", "timestamp"}`, timestamp UTC de la solicitud) y `POST /predict_multiple_rows` (arreglo de filas, mínimo 1 → arreglo de `{"uuid", "prediction", "timestamp"}` en el mismo orden; uuid4 por fila y el mismo timestamp de la solicitud para todas).
- `app/core/config.py`: `Settings` (nombre, versión, `model_dir`).
- `app/schemas/`: `prediction.py` (`HouseFeatures` con las 80 columnas, `PredictionResponse`) y `saludo.py`.
- `app/services/model.py`: `PricingModel` y `get_model()` (carga única con `lru_cache`): `predict_many` selecciona `features`, fija tipos, predice en una sola llamada y aplica `expm1`; `predict_one` lo reutiliza.
- `proyecto_pd/features.py`: copia de la clase custom del pipeline.
- `models/`: `model.joblib` (pipeline) y `model_metadata.json` (alias, versión, run_id, `features`, `categorical_features`).
- `scripts/export_champion.py`: exporta el alias `champion-*` del registry a `models/`. Usa mlflow y pyyaml (no están en `requirements.txt`): correrlo con `env_house_pricing_a` desde la raíz del repo.

## Ejecutar

```
uvicorn app.main:app --reload          # local, desde la raíz del repo
docker build -t house-pricing-api .
docker run --rm -p 8000:8000 house-pricing-api
```

Prueba rápida sin servidor: `python -c "from fastapi.testclient import TestClient; from app.main import app; print(TestClient(app).get('/health').json())"`.

## Estado y pendientes

- Remoto: https://github.com/jaec29/house_pricing_api (rama `main`).
- Exportado el champion v4 (`champion-gradient-boosting`). `/predict_one_row` validado: coincide exactamente con la predicción en lote sobre `test.csv`, incluidas filas con nulos.
- Pendiente: probar la imagen de Docker con el modelo y `proyecto_pd/` incluidos.
