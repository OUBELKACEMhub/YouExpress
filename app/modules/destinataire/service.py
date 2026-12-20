import logging

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.repository import (
    DestinataireRepository,
    SortField,
    SortOrder,
)
from app.modules.destinataire.schemas import DestinataireCreate, DestinataireUpdate


logger = logging.getLogger(__name__)


class DestinataireService:
    def __init__(self, repository: DestinataireRepository | None = None) -> None:
        self.repository = repository or DestinataireRepository()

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
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
            nom=nom,
            email=email,
        )

    def get(self, db: Session, destinataire_id: int) -> Destinataire:
        destinataire = self.repository.get_by_id(db, destinataire_id)
        if destinataire is None:
            raise NotFoundError(
                f"Le destinataire {destinataire_id} est introuvable."
            )
        return destinataire

    def create(self, db: Session, data: DestinataireCreate) -> Destinataire:
        destinataire = self.repository.create(db, data)
        logger.info("Destinataire cree: id=%s", destinataire.id)
        return destinataire

    def update(
        self,
        db: Session,
        destinataire_id: int,
        data: DestinataireUpdate,
    ) -> Destinataire:
        destinataire = self.get(db, destinataire_id)
        updated_destinataire = self.repository.update(db, destinataire, data)
        logger.info("Destinataire modifie: id=%s", updated_destinataire.id)
        return updated_destinataire

    def delete(self, db: Session, destinataire_id: int) -> None:
        destinataire = self.get(db, destinataire_id)
        self.repository.delete(db, destinataire)
        logger.info("Destinataire supprime: id=%s", destinataire_id)