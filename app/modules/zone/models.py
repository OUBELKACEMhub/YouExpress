from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.livreur.models import Livreur


class Zone(Base):
    __tablename__ = "zone"
    __table_args__ = (UniqueConstraint("nom", name="uq_zone_nom"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    code_postal: Mapped[str] = mapped_column(String(10), nullable=False)

    livreurs: Mapped[list[Livreur]] = relationship(back_populates="zone")
    colis: Mapped[list[Colis]] = relationship(back_populates="zone")