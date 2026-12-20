from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.client_expediteur.schemas import ClientExpediteurRead


def map_client_expediteur_to_schema(
    client: ClientExpediteur,
) -> ClientExpediteurRead:
    return ClientExpediteurRead(
        id=client.id,
        nom=client.nom,
        prenom=client.prenom,
        email=client.email,
        telephone=client.telephone,
        adresse=client.adresse,
    )
    
    
    #mapper : is a file (or function ) to conversion data from type object to json 