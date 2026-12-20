import logging

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.client_expediteur.repository import (
    ClientExpediteurRepository,
    SortField,
    SortOrder,
)
from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
)


logger = logging.getLogger(__name__)


class ClientExpediteurService:
    def __init__(
        self,
        repository: ClientExpediteurRepository | None = None,
    ) -> None:
        self.repository = repository or ClientExpediteurRepository()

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
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
            nom=nom,
            email=email,
        )

    def get(self, db: Session, client_id: int) -> ClientExpediteur:
        client = self.repository.get_by_id(db, client_id)
        if client is None:
            raise NotFoundError(
                f"Le client expediteur {client_id} est introuvable."
            )
        return client

    def create(
        self,
        db: Session,
        data: ClientExpediteurCreate,
    ) -> ClientExpediteur:
        client = self.repository.create(db, data)
        logger.info("Client expediteur cree: id=%s", client.id)
        return client

    def update(
        self,
        db: Session,
        client_id: int,
        data: ClientExpediteurUpdate,
    ) -> ClientExpediteur:
        client = self.get(db, client_id)
        updated_client = self.repository.update(db, client, data)
        logger.info("Client expediteur modifie: id=%s", updated_client.id)
        return updated_client

    def delete(self, db: Session, client_id: int) -> None:
        client = self.get(db, client_id)
        self.repository.delete(db, client)
        logger.info("Client expediteur supprime: id=%s", client_id)