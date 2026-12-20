from pydantic import BaseModel, ConfigDict, Field


class DestinataireBase(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    telephone: str = Field(min_length=1, max_length=20)
    adresse: str = Field(min_length=1, max_length=255)


class DestinataireCreate(DestinataireBase):
    pass


class DestinataireUpdate(DestinataireBase):
    pass


class DestinataireRead(DestinataireBase):
    id: int

    model_config = ConfigDict(from_attributes=True)