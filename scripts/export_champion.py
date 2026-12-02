"""Exporta el modelo champion del Model Registry de proyecto_pd a models/.

Lee el alias `champion-*` del modelo registrado, guarda el sklearn.Pipeline con
joblib en models/model.joblib y sus metadatos (versión, alias, columnas) en
models/model_metadata.json.

Requiere mlflow, que no forma parte del API: ejecutar con el entorno de
entrenamiento desde la raíz del repo:
    python scripts/export_champion.py
    python scripts/export_champion.py --project-dir ../proyecto_pd --output-dir models
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import mlflow
import yaml
from mlflow import MlflowClient

REPO_ROOT = Path(__file__).resolve().parents[1]
# La copia local de proyecto_pd/features.py permite deserializar el pipeline.
sys.path.insert(0, str(REPO_ROOT))

MODEL_NAME = "house-pricing-saleprice"
CHAMPION_PREFIX = "champion-"


def main():
    parser = argparse.ArgumentParser(description="Exporta el champion del registry de MLflow a models/.")
    parser.add_argument("--project-dir", type=Path, default=REPO_ROOT.parent / "proyecto_pd")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "models")
    args = parser.parse_args()

    project_dir = args.project_dir.resolve()
    tracking_uri = f"sqlite:///{(project_dir / 'mlflow.db').as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_registry_uri(tracking_uri)
    client = MlflowClient()

    aliases = client.get_registered_model(MODEL_NAME).aliases
    champion_aliases = [alias for alias in aliases if alias.startswith(CHAMPION_PREFIX)]
    if len(champion_aliases) != 1:
        raise RuntimeError(f"Se esperaba un único alias '{CHAMPION_PREFIX}*', se encontraron: {champion_aliases}")
    alias = champion_aliases[0]
    version = client.get_model_version_by_alias(MODEL_NAME, alias)

    pipeline = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@{alias}")
    config = yaml.safe_load((project_dir / "pipeline_config.yaml").read_text(encoding="utf-8"))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, args.output_dir / "model.joblib")
    metadata = {
        "model_name": MODEL_NAME,
        "alias": alias,
        "version": version.version,
        "run_id": version.run_id,
        "target": config["TARGET"],
        "target_transform": "log1p",
        "features": config["MODEL_FEATURES"],
        "categorical_features": config["CATEGORICAL_FEATURES"],
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }
    (args.output_dir / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Exportado {MODEL_NAME} v{version.version} ({alias}) a {args.output_dir}")


if __name__ == "__main__":
    main()
