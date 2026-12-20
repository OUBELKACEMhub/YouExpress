from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisRead


def map_colis_to_schema(colis: Colis) -> ColisRead:
    return ColisRead(
        id=colis.id,
        description=colis.description,
        poids=colis.poids,
        statut=colis.statut,
        priorite=colis.priorite,
        ville_destination=colis.ville_destination,
        livreur_id=colis.livreur_id,
        client_expediteur_id=colis.client_expediteur_id,
        destinataire_id=colis.destinataire_id,
        zone_id=colis.zone_id,
    )