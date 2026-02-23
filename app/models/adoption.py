from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Adoption(Base):
    __tablename__ = "adoption"

    id: Mapped[int] = mapped_column(primary_key=True)

    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id"), nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("owner.id"), nullable=False)

    adopted_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    transfer_action_id: Mapped[int | None] = mapped_column(ForeignKey("action.id"), nullable=True)
    contract_action_id: Mapped[int | None] = mapped_column(ForeignKey("action.id"), nullable=True)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="adoptions")
    owner = relationship("Owner", back_populates="adoptions")
    transfer_action = relationship("Action", foreign_keys=[transfer_action_id])
    contract_action = relationship("Action", foreign_keys=[contract_action_id])
