from __future__ import annotations

import datetime as dt

from pydantic import Field

from app.schemas.common import APIModel


class BidCreate(APIModel):
    municipality_id: int
    number: str = Field(min_length=1, max_length=50)
    bid_date: dt.date
    address: str = Field(min_length=1, max_length=500)
    status: str = "CREATED"
    animal_ids: list[int] = Field(default_factory=list)


class BidRead(APIModel):
    id: int
    municipality_id: int
    number: str
    bid_date: dt.date
    address: str
    status: str
    animal_ids: list[int] = Field(default_factory=list)
