from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.schemas import DestinataireRead


def map_destinataire_to_schema(destinataire: Destinataire) -> DestinataireRead:
    return DestinataireRead(
        id=destinataire.id,
        nom=destinataire.nom,
        prenom=destinataire.prenom,
        email=destinataire.email,
        telephone=destinataire.telephone,
        adresse=destinataire.adresse,
    )