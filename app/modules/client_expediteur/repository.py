from typing import Literal

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
)


SortField = Literal["id", "nom", "prenom", "email"]
SortOrder = Literal["asc", "desc"]


class ClientExpediteurRepository:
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
    ) -> tuple[list[ClientExpediteur], int]:
        filters: list[ColumnElement[bool]] = []
        if nom is not None:
            filters.append(ClientExpediteur.nom.ilike(f"%{nom}%"))
        if email is not None:
            filters.append(ClientExpediteur.email.ilike(f"%{email}%"))

        sort_column = {
            "id": ClientExpediteur.id,
            "nom": ClientExpediteur.nom,
            "prenom": ClientExpediteur.prenom,
            "email": ClientExpediteur.email,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        clients = db.scalars(
            select(ClientExpediteur)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(
            select(func.count())
            .select_from(ClientExpediteur)
            .where(*filters)
        )
        return list(clients), total or 0

    def get_by_id(self, db: Session, client_id: int) -> ClientExpediteur | None:
        return db.get(ClientExpediteur, client_id)

    def create(
        self,
        db: Session,
        data: ClientExpediteurCreate,
    ) -> ClientExpediteur:
        client = ClientExpediteur(**data.model_dump())
        db.add(client)
        db.commit()
        db.refresh(client)
        return client

    def update(
        self,
        db: Session,
        client: ClientExpediteur,
        data: ClientExpediteurUpdate,
    ) -> ClientExpediteur:
        for field, value in data.model_dump().items():
            setattr(client, field, value)
        db.commit()
        db.refresh(client)
        return client

    def delete(self, db: Session, client: ClientExpediteur) -> None:
        db.delete(client)
        db.commit()