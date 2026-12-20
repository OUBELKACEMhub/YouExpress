from pydantic import BaseModel, ConfigDict, Field


class LivreurBase(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    zone_id: int = Field(gt=0)


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(LivreurBase):
    pass


class LivreurRead(LivreurBase):
    id: int

    model_config = ConfigDict(from_attributes=True)