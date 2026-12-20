from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.historique_statut.models import HistoriqueStatut
    from app.modules.zone.models import Zone


class Livreur(Base):
    __tablename__ = "livreur"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(100), nullable=False)
    zone_id: Mapped[int] = mapped_column(ForeignKey("zone.id"), nullable=False)

    zone: Mapped[Zone] = relationship(back_populates="livreurs")
    colis: Mapped[list[Colis]] = relationship(back_populates="livreur")
    historiques_statut: Mapped[list[HistoriqueStatut]] = relationship(
        back_populates="livreur"
    )