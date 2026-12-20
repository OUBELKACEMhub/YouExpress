from typing import Literal

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.colis.models import StatutColis
from app.modules.historique_statut.models import HistoriqueStatut


SortField = Literal["id", "timestamp", "colis_id"]
SortOrder = Literal["asc", "desc"]


class HistoriqueStatutRepository:
    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        sort_by: SortField,
        sort_order: SortOrder,
        colis_id: int | None,
        nouveau_statut: StatutColis | None,
    ) -> tuple[list[HistoriqueStatut], int]:
        filters: list[ColumnElement[bool]] = []
        if colis_id is not None:
            filters.append(HistoriqueStatut.colis_id == colis_id)
        if nouveau_statut is not None:
            filters.append(HistoriqueStatut.nouveau_statut == nouveau_statut)

        sort_column = {
            "id": HistoriqueStatut.id,
            "timestamp": HistoriqueStatut.timestamp,
            "colis_id": HistoriqueStatut.colis_id,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        historiques = db.scalars(
            select(HistoriqueStatut)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(
            select(func.count())
            .select_from(HistoriqueStatut)
            .where(*filters)
        )
        return list(historiques), total or 0

    def get_by_id(
        self,
        db: Session,
        historique_id: int,
    ) -> HistoriqueStatut | None:
        return db.get(HistoriqueStatut, historique_id)