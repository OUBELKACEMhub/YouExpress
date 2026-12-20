from app.core.database import Base
from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.colis.models import Colis, Priorite, StatutColis
from app.modules.destinataire.models import Destinataire
from app.modules.historique_statut.models import HistoriqueStatut
from app.modules.livreur.models import Livreur
from app.modules.zone.models import Zone


__all__ = [
    "Base",
    "ClientExpediteur",
    "Colis",
    "Destinataire",
    "HistoriqueStatut",
    "Livreur",
    "Priorite",
    "StatutColis",
    "Zone",
]
