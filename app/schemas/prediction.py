"""Esquemas de entrada y salida de la predicción de SalePrice.

La entrada replica una fila cruda del dataset (mismos nombres de columna que
train.csv/test.csv, sin SalePrice). Las 30 columnas que usa el modelo son
obligatorias pero aceptan null (el pipeline imputa los faltantes). El resto es
opcional y el pipeline las descarta.
"""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HouseFeatures(BaseModel):
    """Una fila cruda del dataset House Prices."""

    model_config = ConfigDict(populate_by_name=True)

    Id: int | None = None
    MSSubClass: int | None = None
    MSZoning: str | None = None
    LotFrontage: float | None
    LotArea: int | None = None
    Street: str | None = None
    Alley: str | None = None
    LotShape: str | None = None
    LandContour: str | None = None
    Utilities: str | None = None
    LotConfig: str | None = None
    LandSlope: str | None = None
    Neighborhood: str | None
    Condition1: str | None = None
    Condition2: str | None = None
    BldgType: str | None = None
    HouseStyle: str | None = None
    OverallQual: float | None
    OverallCond: int | None = None
    YearBuilt: float | None
    YearRemodAdd: float | None
    RoofStyle: str | None = None
    RoofMatl: str | None = None
    Exterior1st: str | None = None
    Exterior2nd: str | None = None
    MasVnrType: str | None = None
    MasVnrArea: float | None
    ExterQual: str | None
    ExterCond: str | None = None
    Foundation: str | None
    BsmtQual: str | None
    BsmtCond: str | None = None
    BsmtExposure: str | None = None
    BsmtFinType1: str | None
    BsmtFinSF1: float | None
    BsmtFinType2: str | None = None
    BsmtFinSF2: float | None = None
    BsmtUnfSF: float | None = None
    TotalBsmtSF: float | None
    Heating: str | None = None
    HeatingQC: str | None
    CentralAir: str | None = None
    Electrical: str | None = None
    first_flr_sf: float | None = Field(alias="1stFlrSF")
    second_flr_sf: float | None = Field(None, alias="2ndFlrSF")
    LowQualFinSF: float | None = None
    GrLivArea: float | None
    BsmtFullBath: float | None
    BsmtHalfBath: float | None = None
    FullBath: float | None
    HalfBath: float | None
    BedroomAbvGr: float | None
    KitchenAbvGr: float | None
    KitchenQual: str | None
    TotRmsAbvGrd: float | None
    Functional: str | None = None
    Fireplaces: float | None
    FireplaceQu: str | None
    GarageType: str | None
    GarageYrBlt: float | None
    GarageFinish: str | None
    GarageCars: float | None
    GarageArea: float | None
    GarageQual: str | None = None
    GarageCond: str | None = None
    PavedDrive: str | None = None
    WoodDeckSF: float | None = None
    OpenPorchSF: float | None = None
    EnclosedPorch: float | None = None
    three_ssn_porch: float | None = Field(None, alias="3SsnPorch")
    ScreenPorch: float | None = None
    PoolArea: float | None
    PoolQC: str | None = None
    Fence: str | None = None
    MiscFeature: str | None = None
    MiscVal: float | None = None
    MoSold: int | None = None
    YrSold: int | None = None
    SaleType: str | None = None
    SaleCondition: str | None = None

    def to_row(self) -> dict:
        """Fila con los nombres originales de las columnas."""
        return self.model_dump(by_alias=True)


class PredictionResponse(BaseModel):
    prediction: float = Field(description="SalePrice estimado en dólares.")
    timestamp: datetime = Field(description="Momento (UTC) en que se recibió la solicitud.")


class RowPredictionResponse(BaseModel):
    uuid: UUID = Field(description="Identificador único generado para esta predicción.")
    prediction: float = Field(description="SalePrice estimado en dólares.")
    timestamp: datetime = Field(description="Momento (UTC) en que se recibió la solicitud.")


# Entrada de /predict_multiple_rows: arreglo con al menos una fila.
HouseFeaturesList = Annotated[list[HouseFeatures], Field(min_length=1)]
