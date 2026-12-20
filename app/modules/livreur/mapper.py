from app.modules.livreur.models import Livreur
from app.modules.livreur.schemas import LivreurRead


def map_livreur_to_schema(livreur: Livreur) -> LivreurRead:
    return LivreurRead(
        id=livreur.id,
        nom=livreur.nom,
        prenom=livreur.prenom,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        zone_id=livreur.zone_id,
    )