from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(ZoneBase):
    pass


class ZoneRead(ZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)