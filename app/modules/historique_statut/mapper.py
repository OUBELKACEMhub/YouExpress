from app.modules.historique_statut.models import HistoriqueStatut
from app.modules.historique_statut.schemas import HistoriqueStatutRead


def map_historique_statut_to_schema(
    historique: HistoriqueStatut,
) -> HistoriqueStatutRead:
    return HistoriqueStatutRead(
        id=historique.id,
        colis_id=historique.colis_id,
        ancien_statut=historique.ancien_statut,
        nouveau_statut=historique.nouveau_statut,
        timestamp=historique.timestamp,
        livreur_id=historique.livreur_id,
    )