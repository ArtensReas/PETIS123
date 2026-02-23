from __future__ import annotations

import datetime as dt

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class Action(Base, TimestampMixin):
    __tablename__ = "action"

    id: Mapped[int] = mapped_column(primary_key=True)

    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id"), nullable=False)
    org_id: Mapped[int | None] = mapped_column(ForeignKey("organization.id"), nullable=True)

    type: Mapped[str] = mapped_column("kind", String(50), nullable=False)  # e.g. TRANSFER, EUTHANASIA, UTILIZATION, ADOPTION
    doc_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    doc_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON as text for now

    animal = relationship("Animal", back_populates="actions")
    org = relationship("Organization", back_populates="actions")
    files = relationship("FileObject", back_populates="action")
