from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.colis.mapper import map_colis_to_schema
from app.modules.colis.models import Priorite, StatutColis
from app.modules.colis.schemas import (
    ColisCreate,
    ColisAssign,
    ColisRead,
    ColisStatusUpdate,
    ColisUpdate,
)
from app.modules.colis.service import ColisService


router = APIRouter(prefix="/colis", tags=["Colis"])
colis_service = ColisService()


@router.post("", response_model=ColisRead, status_code=status.HTTP_201_CREATED)
def create_colis(data: ColisCreate, db: DbSession) -> ColisRead:
    return map_colis_to_schema(colis_service.create(db, data))


@router.get("", response_model=Page[ColisRead])
def list_colis(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    search: Annotated[str | None, Query(min_length=1, max_length=255)] = None,
    sort_by: Literal[
        "id",
        "statut",
        "priorite",
        "poids",
        "ville_destination",
    ] = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    statut: StatutColis | None = None,
    priorite: Priorite | None = None,
    client_expediteur_id: Annotated[int | None, Query(gt=0)] = None,
    destinataire_id: Annotated[int | None, Query(gt=0)] = None,
    zone_id: Annotated[int | None, Query(gt=0)] = None,
    livreur_id: Annotated[int | None, Query(gt=0)] = None,
) -> Page[ColisRead]:
    colis, total = colis_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        statut=statut,
        priorite=priorite,
        client_expediteur_id=client_expediteur_id,
        destinataire_id=destinataire_id,
        zone_id=zone_id,
        livreur_id=livreur_id,
    )
    return Page[ColisRead](
        items=[map_colis_to_schema(item) for item in colis],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{colis_id}", response_model=ColisRead)
def get_colis(
    colis_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ColisRead:
    return map_colis_to_schema(colis_service.get(db, colis_id))


@router.put("/{colis_id}", response_model=ColisRead)
def update_colis(
    data: ColisUpdate,
    colis_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ColisRead:
    return map_colis_to_schema(colis_service.update(db, colis_id, data))


@router.patch("/{colis_id}/statut", response_model=ColisRead)
def update_colis_status(
    data: ColisStatusUpdate,
    colis_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ColisRead:
    return map_colis_to_schema(
        colis_service.update_status(db, colis_id, data.statut)
    )


@router.put("/{colis_id}/affectation", response_model=ColisRead)
def assign_colis(
    data: ColisAssign,
    colis_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ColisRead:
    return map_colis_to_schema(
        colis_service.assign(db, colis_id, data.livreur_id)
    )


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_colis(
    colis_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> Response:
    colis_service.delete(db, colis_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)