from typing import Literal

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.schemas import DestinataireCreate, DestinataireUpdate


SortField = Literal["id", "nom", "prenom", "email"]
SortOrder = Literal["asc", "desc"]


class DestinataireRepository:
    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        sort_by: SortField,
        sort_order: SortOrder,
        nom: str | None,
        email: str | None,
    ) -> tuple[list[Destinataire], int]:
        filters: list[ColumnElement[bool]] = []
        if nom is not None:
            filters.append(Destinataire.nom.ilike(f"%{nom}%"))
        if email is not None:
            filters.append(Destinataire.email.ilike(f"%{email}%"))

        sort_column = {
            "id": Destinataire.id,
            "nom": Destinataire.nom,
            "prenom": Destinataire.prenom,
            "email": Destinataire.email,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        destinataires = db.scalars(
            select(Destinataire)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(
            select(func.count()).select_from(Destinataire).where(*filters)
        )
        return list(destinataires), total or 0

    def get_by_id(self, db: Session, destinataire_id: int) -> Destinataire | None:
        return db.get(Destinataire, destinataire_id)

    def create(self, db: Session, data: DestinataireCreate) -> Destinataire:
        destinataire = Destinataire(**data.model_dump())
        db.add(destinataire)
        db.commit()
        db.refresh(destinataire)
        return destinataire

    def update(
        self,
        db: Session,
        destinataire: Destinataire,
        data: DestinataireUpdate,
    ) -> Destinataire:
        for field, value in data.model_dump().items():
            setattr(destinataire, field, value)
        db.commit()
        db.refresh(destinataire)
        return destinataire

    def delete(self, db: Session, destinataire: Destinataire) -> None:
        db.delete(destinataire)
        db.commit()