from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.client_expediteur.mapper import map_client_expediteur_to_schema
from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurRead,
    ClientExpediteurUpdate,
)
from app.modules.client_expediteur.service import ClientExpediteurService


router = APIRouter(prefix="/clients-expediteurs", tags=["Clients expediteurs"])
client_expediteur_service = ClientExpediteurService()


@router.post(
    "",
    response_model=ClientExpediteurRead,
    status_code=status.HTTP_201_CREATED,
)
def create_client_expediteur(
    data: ClientExpediteurCreate,
    db: DbSession,
) -> ClientExpediteurRead:
    client = client_expediteur_service.create(db, data)
    return map_client_expediteur_to_schema(client)


@router.get("", response_model=Page[ClientExpediteurRead])
def list_clients_expediteurs(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    sort_by: Literal["id", "nom", "prenom", "email"] = "nom",
    sort_order: Literal["asc", "desc"] = "asc",
    nom: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    email: Annotated[str | None, Query(min_length=1, max_length=255)] = None,
) -> Page[ClientExpediteurRead]:
    clients, total = client_expediteur_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        sort_by=sort_by,
        sort_order=sort_order,
        nom=nom,
        email=email,
    )
    return Page[ClientExpediteurRead](
        items=[map_client_expediteur_to_schema(client) for client in clients],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{client_id}", response_model=ClientExpediteurRead)
def get_client_expediteur(
    client_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ClientExpediteurRead:
    client = client_expediteur_service.get(db, client_id)
    return map_client_expediteur_to_schema(client)


@router.put("/{client_id}", response_model=ClientExpediteurRead)
def update_client_expediteur(
    data: ClientExpediteurUpdate,
    client_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ClientExpediteurRead:
    client = client_expediteur_service.update(db, client_id, data)
    return map_client_expediteur_to_schema(client)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_client_expediteur(
    client_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> Response:
    client_expediteur_service.delete(db, client_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)