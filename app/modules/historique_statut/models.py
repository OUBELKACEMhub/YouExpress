from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.models import StatutColis

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.livreur.models import Livreur


ancien_statut_type = SAEnum(
    StatutColis,
    native_enum=False,
    create_constraint=True,
    name="ck_historique_statut_ancien",
)
nouveau_statut_type = SAEnum(
    StatutColis,
    native_enum=False,
    create_constraint=True,
    name="ck_historique_statut_nouveau",
)


class HistoriqueStatut(Base):
    __tablename__ = "historique_statut"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    colis_id: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE"),
        nullable=False,
    )
    ancien_statut: Mapped[StatutColis | None] = mapped_column(
        ancien_statut_type,
        nullable=True,
    )
    nouveau_statut: Mapped[StatutColis] = mapped_column(
        nouveau_statut_type,
        nullable=False,
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreur.id", ondelete="SET NULL"),
        nullable=True,
    )

    colis: Mapped[Colis] = relationship(back_populates="historiques_statut")
    livreur: Mapped[Livreur | None] = relationship(
        back_populates="historiques_statut"
    )