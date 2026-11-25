# House Pricing API

API para generar en línea predicciones de `SalePrice` (precio de venta de viviendas) con el modelo champion del proyecto [proyecto_pd](https://github.com/jaec29/proyecto_pd).

El API es independiente de MLflow: el modelo champion se exporta desde el Model Registry de `proyecto_pd` a la carpeta `models/` de este repositorio, y desde ahí lo carga el servicio. Así la imagen de Docker contiene todo lo necesario para predecir.

## Estructura

```
house_pricing_api/
├── app/
│   ├── main.py            <- Crea la aplicación FastAPI y registra las rutas
│   ├── api/
│   │   └── routes.py      <- Endpoints (/health; /predict se agrega al integrar el modelo)
│   ├── core/
│   │   └── config.py      <- Configuración (nombre, versión, ruta del modelo vía MODEL_DIR)
│   ├── schemas/           <- Modelos Pydantic de entrada y salida de las predicciones
│   └── services/          <- Carga del modelo y lógica de predicción
├── models/                <- Modelo champion exportado desde proyecto_pd
├── scripts/               <- Utilidades, como la exportación del champion
├── Dockerfile             <- Imagen del API servida con uvicorn en el puerto 8000
├── requirements.txt       <- Dependencias con versiones fijas
└── README.md
```

`requirements.txt` fija scikit-learn, feature-engine, pandas, numpy, scipy y joblib en las mismas versiones del entorno de entrenamiento (`env_house_pricing_a`). Un modelo serializado con joblib debe cargarse con las mismas versiones con las que se entrenó; cámbialas solo junto con un reentrenamiento.

## Ejecución local

Desde la raíz de este repositorio, con Python 3.11:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

En macOS o Linux, activa el entorno con `source .venv/bin/activate`.

- Estado del servicio: http://127.0.0.1:8000/health
- Documentación interactiva: http://127.0.0.1:8000/docs

Para detenerlo, pulsa `Ctrl + C`.

## Docker

```
docker build -t house-pricing-api .
docker run --rm -p 8000:8000 house-pricing-api
```

El servicio queda en http://127.0.0.1:8000. La imagen copia `app/` y `models/`, así que exporta el modelo a `models/` antes de construirla.

## Configuración

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `MODEL_DIR` | `models/` del repositorio (`/app/models` en Docker) | Carpeta de donde se carga el modelo |

## Próximos pasos

1. Exportar el champion del Model Registry de `proyecto_pd` a `models/`.
2. Definir los esquemas de entrada y salida en `app/schemas/`.
3. Implementar la carga del modelo y la predicción en `app/services/`.
4. Agregar el endpoint `/predict` en `app/api/routes.py`.
