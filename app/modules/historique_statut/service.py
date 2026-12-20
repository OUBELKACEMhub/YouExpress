from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.colis.models import StatutColis
from app.modules.historique_statut.models import HistoriqueStatut
from app.modules.historique_statut.repository import (
    HistoriqueStatutRepository,
    SortField,
    SortOrder,
)


class HistoriqueStatutService:
    def __init__(
        self,
        repository: HistoriqueStatutRepository | None = None,
    ) -> None:
        self.repository = repository or HistoriqueStatutRepository()

    def list(
        self,
        db: Session,
        *,
        offset: int,
        limit: int,
        sort_by: SortField,
        sort_order: SortOrder,
        colis_id: int | None,
        nouveau_statut: StatutColis | None,
    ) -> tuple[list[HistoriqueStatut], int]:
        return self.repository.list(
            db,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
            colis_id=colis_id,
            nouveau_statut=nouveau_statut,
        )

    def get(self, db: Session, historique_id: int) -> HistoriqueStatut:
        historique = self.repository.get_by_id(db, historique_id)
        if historique is None:
            raise NotFoundError(
                f"L'historique de statut {historique_id} est introuvable."
            )
        return historique