from __future__ import annotations

from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SAEnum
from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.client_expediteur.models import ClientExpediteur
    from app.modules.destinataire.models import Destinataire
    from app.modules.historique_statut.models import HistoriqueStatut
    from app.modules.livreur.models import Livreur
    from app.modules.zone.models import Zone


class StatutColis(str, PyEnum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class Priorite(str, PyEnum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


statut_colis_type = SAEnum(
    StatutColis,
    native_enum=False,
    create_constraint=True,
    name="ck_colis_statut",
)
priorite_type = SAEnum(
    Priorite,
    native_enum=False,
    create_constraint=True,
    name="ck_colis_priorite",
)


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    poids: Mapped[float] = mapped_column(Float, nullable=False)
    statut: Mapped[StatutColis] = mapped_column(
        statut_colis_type,
        default=StatutColis.CREE,
        server_default=StatutColis.CREE.value,
        nullable=False,
    )
    priorite: Mapped[Priorite] = mapped_column(
        priorite_type,
        default=Priorite.NORMALE,
        server_default=Priorite.NORMALE.value,
        nullable=False,
    )
    ville_destination: Mapped[str] = mapped_column(String(100), nullable=False)
    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreur.id", ondelete="SET NULL"),
        nullable=True,
    )
    client_expediteur_id: Mapped[int] = mapped_column(
        ForeignKey("client_expediteur.id"),
        nullable=False,
    )
    destinataire_id: Mapped[int] = mapped_column(
        ForeignKey("destinataire.id"),
        nullable=False,
    )
    zone_id: Mapped[int] = mapped_column(ForeignKey("zone.id"), nullable=False)

    livreur: Mapped[Livreur | None] = relationship(back_populates="colis")
    client_expediteur: Mapped[ClientExpediteur] = relationship(
        back_populates="colis"
    )
    destinataire: Mapped[Destinataire] = relationship(back_populates="colis")
    zone: Mapped[Zone] = relationship(back_populates="colis")
    historiques_statut: Mapped[list[HistoriqueStatut]] = relationship(
        back_populates="colis",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )