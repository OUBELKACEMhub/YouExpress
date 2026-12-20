import logging

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.livreur.models import Livreur
from app.modules.livreur.repository import (
    LivreurRepository,
    SortField,
    SortOrder,
)
from app.modules.livreur.schemas import LivreurCreate, LivreurUpdate
from app.modules.zone.models import Zone


logger = logging.getLogger(__name__)


class LivreurService:
    def __init__(self, repository: LivreurRepository | None = None) -> None:
        self.repository = repository or LivreurRepository()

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
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
            nom=nom,
            zone_id=zone_id,
        )

    def get(self, db: Session, livreur_id: int) -> Livreur:
        livreur = self.repository.get_by_id(db, livreur_id)
        if livreur is None:
            raise NotFoundError(f"Le livreur {livreur_id} est introuvable.")
        return livreur

    def _validate_zone(self, db: Session, zone_id: int) -> None:
        if db.get(Zone, zone_id) is None:
            raise NotFoundError(f"La zone {zone_id} est introuvable.")

    def create(self, db: Session, data: LivreurCreate) -> Livreur:
        self._validate_zone(db, data.zone_id)
        livreur = self.repository.create(db, data)
        logger.info("Livreur cree: id=%s", livreur.id)
        return livreur

    def update(
        self,
        db: Session,
        livreur_id: int,
        data: LivreurUpdate,
    ) -> Livreur:
        livreur = self.get(db, livreur_id)
        self._validate_zone(db, data.zone_id)
        updated_livreur = self.repository.update(db, livreur, data)
        logger.info("Livreur modifie: id=%s", updated_livreur.id)
        return updated_livreur

    def delete(self, db: Session, livreur_id: int) -> None:
        livreur = self.get(db, livreur_id)
        self.repository.delete(db, livreur)
        logger.info("Livreur supprime: id=%s", livreur_id)