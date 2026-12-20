from typing import Literal

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.livreur.models import Livreur
from app.modules.livreur.schemas import LivreurCreate, LivreurUpdate


SortField = Literal["id", "nom", "prenom", "vehicule", "zone_id"]
SortOrder = Literal["asc", "desc"]


class LivreurRepository:
    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        sort_by: SortField,
        sort_order: SortOrder,
        nom: str | None,
        zone_id: int | None,
    ) -> tuple[list[Livreur], int]:
        filters: list[ColumnElement[bool]] = []
        if nom is not None:
            filters.append(Livreur.nom.ilike(f"%{nom}%"))
        if zone_id is not None:
            filters.append(Livreur.zone_id == zone_id)

        sort_column = {
            "id": Livreur.id,
            "nom": Livreur.nom,
            "prenom": Livreur.prenom,
            "vehicule": Livreur.vehicule,
            "zone_id": Livreur.zone_id,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        livreurs = db.scalars(
            select(Livreur)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(
            select(func.count()).select_from(Livreur).where(*filters)
        )
        return list(livreurs), total or 0

    def get_by_id(self, db: Session, livreur_id: int) -> Livreur | None:
        return db.get(Livreur, livreur_id)

    def create(self, db: Session, data: LivreurCreate) -> Livreur:
        livreur = Livreur(**data.model_dump())
        db.add(livreur)
        db.commit()
        db.refresh(livreur)
        return livreur

    def update(
        self,
        db: Session,
        livreur: Livreur,
        data: LivreurUpdate,
    ) -> Livreur:
        for field, value in data.model_dump().items():
            setattr(livreur, field, value)
        db.commit()
        db.refresh(livreur)
        return livreur

    def delete(self, db: Session, livreur: Livreur) -> None:
        db.delete(livreur)
        db.commit()