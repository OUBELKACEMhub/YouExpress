import logging

from sqlalchemy.orm import Session

from app.core.exceptions import InvalidStatusTransition, NotFoundError
from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.colis.models import Colis, Priorite, StatutColis
from app.modules.colis.repository import ColisRepository, SortField, SortOrder
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.destinataire.models import Destinataire
from app.modules.livreur.models import Livreur
from app.modules.zone.models import Zone


logger = logging.getLogger(__name__)

_NEXT_STATUT = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}


class ColisService:
    def __init__(self, repository: ColisRepository | None = None) -> None:
        self.repository = repository or ColisRepository()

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
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
            statut=statut,
            priorite=priorite,
            client_expediteur_id=client_expediteur_id,
            destinataire_id=destinataire_id,
            zone_id=zone_id,
            livreur_id=livreur_id,
        )

    def get(self, db: Session, colis_id: int) -> Colis:
        colis = self.repository.get_by_id(db, colis_id)
        if colis is None:
            raise NotFoundError(f"Le colis {colis_id} est introuvable.")
        return colis

    def _validate_references(
        self,
        db: Session,
        *,
        client_expediteur_id: int,
        destinataire_id: int,
        zone_id: int,
        livreur_id: int | None,
    ) -> None:
        if db.get(ClientExpediteur, client_expediteur_id) is None:
            raise NotFoundError(
                f"Le client expediteur {client_expediteur_id} est introuvable."
            )
        if db.get(Destinataire, destinataire_id) is None:
            raise NotFoundError(f"Le destinataire {destinataire_id} est introuvable.")
        if db.get(Zone, zone_id) is None:
            raise NotFoundError(f"La zone {zone_id} est introuvable.")
        if livreur_id is not None and db.get(Livreur, livreur_id) is None:
            raise NotFoundError(f"Le livreur {livreur_id} est introuvable.")

    def create(self, db: Session, data: ColisCreate) -> Colis:
        self._validate_references(
            db,
            client_expediteur_id=data.client_expediteur_id,
            destinataire_id=data.destinataire_id,
            zone_id=data.zone_id,
            livreur_id=data.livreur_id,
        )
        colis = self.repository.create(db, data)
        logger.info("Colis cree: id=%s", colis.id)
        return colis

    def update(self, db: Session, colis_id: int, data: ColisUpdate) -> Colis:
        colis = self.get(db, colis_id)
        self._validate_references(
            db,
            client_expediteur_id=data.client_expediteur_id,
            destinataire_id=data.destinataire_id,
            zone_id=data.zone_id,
            livreur_id=data.livreur_id,
        )
        updated_colis = self.repository.update(db, colis, data)
        logger.info("Colis modifie: id=%s", updated_colis.id)
        return updated_colis

    def update_status(
        self,
        db: Session,
        colis_id: int,
        statut: StatutColis,
    ) -> Colis:
        colis = self.get(db, colis_id)
        expected_status = _NEXT_STATUT.get(colis.statut)
        if expected_status != statut:
            raise InvalidStatusTransition(
                f"Transition de statut invalide pour le colis {colis_id}: "
                f"{colis.statut.value} vers {statut.value}.",
                details={
                    "statut_actuel": colis.statut.value,
                    "statut_demande": statut.value,
                    "statut_attendu": (
                        expected_status.value if expected_status is not None else None
                    ),
                },
            )
        updated_colis = self.repository.update_status(db, colis, statut)
        logger.info(
            "Statut du colis modifie: id=%s, statut=%s",
            updated_colis.id,
            updated_colis.statut.value,
        )
        return updated_colis

    def assign(self, db: Session, colis_id: int, livreur_id: int) -> Colis:
        colis = self.get(db, colis_id)
        if db.get(Livreur, livreur_id) is None:
            raise NotFoundError(f"Le livreur {livreur_id} est introuvable.")
        assigned_colis = self.repository.assign(db, colis, livreur_id)
        logger.info(
            "Colis affecte: colis_id=%s, livreur_id=%s",
            assigned_colis.id,
            livreur_id,
        )
        return assigned_colis

    def delete(self, db: Session, colis_id: int) -> None:
        colis = self.get(db, colis_id)
        self.repository.delete(db, colis)
        logger.info("Colis supprime: id=%s", colis_id)