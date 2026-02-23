from __future__ import annotations

import datetime as dt

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class VetExam(Base):
    __tablename__ = "vet_exam"

    id: Mapped[int] = mapped_column(primary_key=True)
    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id"), nullable=False)

    examined_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    vet_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    result: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendations: Mapped[str | None] = mapped_column(Text, nullable=True)

    vaccinated: Mapped[bool] = mapped_column(Boolean, server_default="false")
    vaccination_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    sterilized: Mapped[bool] = mapped_column(Boolean, server_default="false")
    sterilization_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="vet_exams")
