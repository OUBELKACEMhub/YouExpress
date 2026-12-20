from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.models import Priorite, StatutColis


class ColisBase(BaseModel):
    description: str = Field(min_length=1)
    poids: float = Field(gt=0)
    priorite: Priorite
    ville_destination: str = Field(min_length=1, max_length=100)
    livreur_id: int | None = Field(gt=0)
    client_expediteur_id: int = Field(gt=0)
    destinataire_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ColisCreate(ColisBase):
    priorite: Priorite = Priorite.NORMALE
    livreur_id: int | None = None


class ColisUpdate(ColisBase):
    pass


class ColisStatusUpdate(BaseModel):
    statut: StatutColis


class ColisAssign(BaseModel):
    livreur_id: int = Field(gt=0)


class ColisRead(ColisBase):
    id: int
    statut: StatutColis

    model_config = ConfigDict(from_attributes=True)