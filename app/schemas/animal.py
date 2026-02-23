from __future__ import annotations

from pydantic import Field

from app.schemas.common import APIModel


class AnimalCreate(APIModel):
    ident_number: str = Field(min_length=1, max_length=50)
    breed: str | None = None
    sex: str | None = None
    age: int | None = None
    weight_kg: float | None = None
    special_marks: list[str] = Field(default_factory=list)
    address: str | None = None
    # location пока опускаем из API, добавим GeoJSON на следующем шаге


class AnimalRead(APIModel):
    id: int
    ident_number: str
    status: str
    breed: str | None
    sex: str | None
    age: int | None
    weight_kg: float | None
    special_marks: list[str] = Field(default_factory=list)
    address: str | None
