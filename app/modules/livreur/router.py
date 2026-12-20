from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.livreur.mapper import map_livreur_to_schema
from app.modules.livreur.schemas import LivreurCreate, LivreurRead, LivreurUpdate
from app.modules.livreur.service import LivreurService


router = APIRouter(prefix="/livreurs", tags=["Livreurs"])
livreur_service = LivreurService()


@router.post("", response_model=LivreurRead, status_code=status.HTTP_201_CREATED)
def create_livreur(data: LivreurCreate, db: DbSession) -> LivreurRead:
    return map_livreur_to_schema(livreur_service.create(db, data))


@router.get("", response_model=Page[LivreurRead])
def list_livreurs(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    sort_by: Literal["id", "nom", "prenom", "vehicule", "zone_id"] = "nom",
    sort_order: Literal["asc", "desc"] = "asc",
    nom: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    zone_id: Annotated[int | None, Query(gt=0)] = None,
) -> Page[LivreurRead]:
    livreurs, total = livreur_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        sort_by=sort_by,
        sort_order=sort_order,
        nom=nom,
        zone_id=zone_id,
    )
    return Page[LivreurRead](
        items=[map_livreur_to_schema(livreur) for livreur in livreurs],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{livreur_id}", response_model=LivreurRead)
def get_livreur(
    livreur_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> LivreurRead:
    return map_livreur_to_schema(livreur_service.get(db, livreur_id))


@router.put("/{livreur_id}", response_model=LivreurRead)
def update_livreur(
    data: LivreurUpdate,
    livreur_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> LivreurRead:
    return map_livreur_to_schema(livreur_service.update(db, livreur_id, data))


@router.delete(
    "/{livreur_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_livreur(
    livreur_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> Response:
    livreur_service.delete(db, livreur_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)