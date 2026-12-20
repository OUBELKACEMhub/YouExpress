import logging

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.zone.models import Zone
from app.modules.zone.repository import (
    SortField,
    SortOrder,
    ZoneRepository,
)
from app.modules.zone.schemas import ZoneCreate, ZoneUpdate


logger = logging.getLogger(__name__)


class ZoneService:
    def __init__(self, repository: ZoneRepository | None = None) -> None:
        self.repository = repository or ZoneRepository()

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
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
            nom=nom,
            code_postal=code_postal,
        )

    def get(self, db: Session, zone_id: int) -> Zone:
        zone = self.repository.get_by_id(db, zone_id)
        if zone is None:
            raise NotFoundError(f"La zone {zone_id} est introuvable.")
        return zone

    def create(self, db: Session, data: ZoneCreate) -> Zone:
        zone = self.repository.create(db, data)
        logger.info("Zone creee: id=%s, code_postal=%s", zone.id, zone.code_postal)
        return zone

    def update(self, db: Session, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get(db, zone_id)
        updated_zone = self.repository.update(db, zone, data)
        logger.info("Zone modifiee: id=%s", updated_zone.id)
        return updated_zone

    def delete(self, db: Session, zone_id: int) -> None:
        zone = self.get(db, zone_id)
        self.repository.delete(db, zone)
        logger.info("Zone supprimee: id=%s", zone_id)
        
        