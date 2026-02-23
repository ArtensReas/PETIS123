from __future__ import annotations

import datetime as dt

from geoalchemy2 import Geometry
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Capture(Base):
    __tablename__ = "capture"

    id: Mapped[int] = mapped_column(primary_key=True)

    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id"), nullable=False)
    bid_id: Mapped[int | None] = mapped_column(ForeignKey("bid.id"), nullable=True)
    special_org_id: Mapped[int] = mapped_column(ForeignKey("organization.id"), nullable=False)

    captured_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326), nullable=True)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="captures")
    bid = relationship("Bid", back_populates="captures")
    special_org = relationship("Organization")
