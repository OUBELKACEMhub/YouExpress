from typing import Literal

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.colis.models import Colis, Priorite, StatutColis
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.historique_statut.models import HistoriqueStatut


SortField = Literal[
    "id",
    "statut",
    "priorite",
    "poids",
    "ville_destination",
]
SortOrder = Literal["asc", "desc"]


class ColisRepository:
    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        search: str | None,
        sort_by: SortField,
        sort_order: SortOrder,
        statut: StatutColis | None,
        priorite: Priorite | None,
        client_expediteur_id: int | None,
        destinataire_id: int | None,
        zone_id: int | None,
        livreur_id: int | None,
    ) -> tuple[list[Colis], int]:
        filters: list[ColumnElement[bool]] = []
        if statut is not None:
            filters.append(Colis.statut == statut)
        if priorite is not None:
            filters.append(Colis.priorite == priorite)
        if client_expediteur_id is not None:
            filters.append(Colis.client_expediteur_id == client_expediteur_id)
        if destinataire_id is not None:
            filters.append(Colis.destinataire_id == destinataire_id)
        if zone_id is not None:
            filters.append(Colis.zone_id == zone_id)
        if livreur_id is not None:
            filters.append(Colis.livreur_id == livreur_id)
        if search is not None:
            search_term = f"%{search}%"
            filters.append(
                or_(
                    Colis.description.ilike(search_term),
                    Colis.ville_destination.ilike(search_term),
                )
            )

        sort_column = {
            "id": Colis.id,
            "statut": Colis.statut,
            "priorite": Colis.priorite,
            "poids": Colis.poids,
            "ville_destination": Colis.ville_destination,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        colis = db.scalars(
            select(Colis)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(select(func.count()).select_from(Colis).where(*filters))
        return list(colis), total or 0

    def get_by_id(self, db: Session, colis_id: int) -> Colis | None:
        return db.get(Colis, colis_id)

    def create(self, db: Session, data: ColisCreate) -> Colis:
        colis = Colis(**data.model_dump())
        db.add(colis)
        db.flush()
        db.add(
            HistoriqueStatut(
                colis_id=colis.id,
                ancien_statut=None,
                nouveau_statut=colis.statut,
                livreur_id=colis.livreur_id,
            )
        )
        db.commit()
        db.refresh(colis)
        return colis

    def update(self, db: Session, colis: Colis, data: ColisUpdate) -> Colis:
        for field, value in data.model_dump().items():
            setattr(colis, field, value)
        db.commit()
        db.refresh(colis)
        return colis

    def update_status(
        self,
        db: Session,
        colis: Colis,
        statut: StatutColis,
    ) -> Colis:
        ancien_statut = colis.statut
        colis.statut = statut
        db.add(
            HistoriqueStatut(
                colis_id=colis.id,
                ancien_statut=ancien_statut,
                nouveau_statut=statut,
                livreur_id=colis.livreur_id,
            )
        )
        db.commit()
        db.refresh(colis)
        return colis

    def assign(self, db: Session, colis: Colis, livreur_id: int) -> Colis:
        colis.livreur_id = livreur_id
        db.commit()
        db.refresh(colis)
        return colis

    def delete(self, db: Session, colis: Colis) -> None:
        db.delete(colis)
        db.commit()