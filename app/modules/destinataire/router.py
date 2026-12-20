from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.destinataire.mapper import map_destinataire_to_schema
from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireRead,
    DestinataireUpdate,
)
from app.modules.destinataire.service import DestinataireService


router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
destinataire_service = DestinataireService()


@router.post("", response_model=DestinataireRead, status_code=status.HTTP_201_CREATED)
def create_destinataire(
    data: DestinataireCreate,
    db: DbSession,
) -> DestinataireRead:
    return map_destinataire_to_schema(destinataire_service.create(db, data))


@router.get("", response_model=Page[DestinataireRead])
def list_destinataires(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    sort_by: Literal["id", "nom", "prenom", "email"] = "nom",
    sort_order: Literal["asc", "desc"] = "asc",
    nom: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    email: Annotated[str | None, Query(min_length=1, max_length=255)] = None,
) -> Page[DestinataireRead]:
    destinataires, total = destinataire_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        sort_by=sort_by,
        sort_order=sort_order,
        nom=nom,
        email=email,
    )
    return Page[DestinataireRead](
        items=[map_destinataire_to_schema(item) for item in destinataires],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{destinataire_id}", response_model=DestinataireRead)
def get_destinataire(
    destinataire_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> DestinataireRead:
    return map_destinataire_to_schema(
        destinataire_service.get(db, destinataire_id)
    )


@router.put("/{destinataire_id}", response_model=DestinataireRead)
def update_destinataire(
    data: DestinataireUpdate,
    destinataire_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> DestinataireRead:
    return map_destinataire_to_schema(
        destinataire_service.update(db, destinataire_id, data)
    )


@router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_destinataire(
    destinataire_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> Response:
    destinataire_service.delete(db, destinataire_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)