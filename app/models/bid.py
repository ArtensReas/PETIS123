from __future__ import annotations

import datetime as dt

from geoalchemy2 import Geometry
from sqlalchemy import Date, ForeignKey, String, Table, Column, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin



bid_animal = Table(
    "bid_animal",
    Base.metadata,
    Column("bid_id", ForeignKey("bid.id", ondelete="CASCADE"), primary_key=True),
    Column("animal_id", ForeignKey("animal.id", ondelete="CASCADE"), primary_key=True),
)
class Bid(Base, TimestampMixin):
    __tablename__ = "bid"

    id: Mapped[int] = mapped_column(primary_key=True)

    municipality_id: Mapped[int] = mapped_column(ForeignKey("organization.id"), nullable=False)

    animals = relationship("Animal", secondary=bid_animal, back_populates="bids", lazy="selectin")
    number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    bid_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="CREATED")
    location: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326), nullable=True)

    municipality = relationship("Organization", back_populates="bids", foreign_keys=[municipality_id])
    captures = relationship("Capture", back_populates="bid")
