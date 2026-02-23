from __future__ import annotations

from sqlalchemy import ForeignKey, String, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from geoalchemy2 import Geometry

from app.db.base import Base
from app.models.common import TimestampMixin
from app.domain.statuses import AnimalStatus


class Animal(Base, TimestampMixin):
    __tablename__ = "animal"

    id: Mapped[int] = mapped_column(primary_key=True)

    ident_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    current_org_id: Mapped[int | None] = mapped_column(ForeignKey("organization.id"), nullable=True)

    status: Mapped[str] = mapped_column(String(50), nullable=False, default="CAPTURED")
    breed: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sex: Mapped[str | None] = mapped_column(String(20), nullable=True)
    age: Mapped[int | None] = mapped_column(nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(nullable=True)
    special_marks: Mapped[str | None] = mapped_column(Text, nullable=True)

    # New normalized special marks (1..N). Legacy `special_marks` column remains for backward compatibility.
    special_marks_items = relationship("AnimalSpecialMark", back_populates="animal", cascade="all, delete-orphan", lazy="selectin")

    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326), nullable=True)

    current_org = relationship("Organization")

    bids = relationship("Bid", secondary="bid_animal", back_populates="animals", lazy="selectin")
    captures = relationship("Capture", back_populates="animal")
    vet_exams = relationship("VetExam", back_populates="animal")
    transfers = relationship("AnimalTransfer", back_populates="animal")
    actions = relationship("Action", back_populates="animal")
    files = relationship("FileObject", back_populates="animal")
    status_history = relationship("AnimalStatusHistory", back_populates="animal")
    adoptions = relationship("Adoption", back_populates="animal")
