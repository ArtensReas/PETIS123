from __future__ import annotations

from sqlalchemy import Column, Integer, ForeignKey, Text, DateTime, func, Index
from sqlalchemy.orm import relationship

from app.db.base import Base


class AnimalSpecialMark(Base):
    __tablename__ = "animal_special_mark"

    id = Column(Integer, primary_key=True)
    animal_id = Column(Integer, ForeignKey("animal.id", ondelete="CASCADE"), nullable=False, index=True)
    mark = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    animal = relationship("Animal", back_populates="special_marks_items")

    __table_args__ = (
        Index("ix_animal_special_mark_animal_id", "animal_id"),
    )
