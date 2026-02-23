from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AnimalTransfer(Base):
    __tablename__ = "animal_transfer"

    id: Mapped[int] = mapped_column(primary_key=True)

    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id"), nullable=False)
    from_org_id: Mapped[int] = mapped_column(ForeignKey("organization.id"), nullable=False)
    to_org_id: Mapped[int | None] = mapped_column(ForeignKey("organization.id"), nullable=True)

    type: Mapped[str] = mapped_column("kind", String(50), nullable=False)  # TO_PVS / TO_SHELTER / TO_OWNER
    transferred_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    action_id: Mapped[int | None] = mapped_column(ForeignKey("action.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="transfers")
    from_org = relationship("Organization", foreign_keys=[from_org_id])
    to_org = relationship("Organization", foreign_keys=[to_org_id])
    action = relationship("Action")
