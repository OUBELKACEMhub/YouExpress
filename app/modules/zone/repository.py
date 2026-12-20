from typing import Literal

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.modules.zone.models import Zone
from app.modules.zone.schemas import ZoneCreate, ZoneUpdate


SortField = Literal["id", "nom", "code_postal"]
SortOrder = Literal["asc", "desc"]


class ZoneRepository:
    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        sort_by: SortField,
        sort_order: SortOrder,
        nom: str | None,
        code_postal: str | None,
    ) -> tuple[list[Zone], int]:
        filters: list[ColumnElement[bool]] = []
        if nom is not None:
            filters.append(Zone.nom.ilike(f"%{nom}%"))
        if code_postal is not None:
            filters.append(Zone.code_postal == code_postal)

        sort_column = {
            "id": Zone.id,
            "nom": Zone.nom,
            "code_postal": Zone.code_postal,
        }[sort_by]
        ordering = desc(sort_column) if sort_order == "desc" else asc(sort_column)

        zones = db.scalars(
            select(Zone)
            .where(*filters)
            .order_by(ordering)
            .offset(offset)
            .limit(limit)
        ).all()
        total = db.scalar(select(func.count()).select_from(Zone).where(*filters))
        return list(zones), total or 0

    def get_by_id(self, db: Session, zone_id: int) -> Zone | None:
        return db.get(Zone, zone_id)

    def create(self, db: Session, data: ZoneCreate) -> Zone:
        zone = Zone(**data.model_dump())
        db.add(zone)
        db.commit()
        db.refresh(zone)
        return zone

    def update(self, db: Session, zone: Zone, data: ZoneUpdate) -> Zone:
        for field, value in data.model_dump().items():
            setattr(zone, field, value)
        db.commit()
        db.refresh(zone)
        return zone

    def delete(self, db: Session, zone: Zone) -> None:
        db.delete(zone)
        db.commit()