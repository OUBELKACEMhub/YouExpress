from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.colis.models import StatutColis
from app.modules.historique_statut.mapper import map_historique_statut_to_schema
from app.modules.historique_statut.schemas import HistoriqueStatutRead
from app.modules.historique_statut.service import HistoriqueStatutService


router = APIRouter(
    prefix="/historique-statuts",
    tags=["Historique des statuts"],
)
historique_statut_service = HistoriqueStatutService()


@router.get("", response_model=Page[HistoriqueStatutRead])
def list_historique_statuts(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    sort_by: Literal["id", "timestamp", "colis_id"] = "timestamp",
    sort_order: Literal["asc", "desc"] = "desc",
    colis_id: Annotated[int | None, Query(gt=0)] = None,
    nouveau_statut: StatutColis | None = None,
) -> Page[HistoriqueStatutRead]:
    historiques, total = historique_statut_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        sort_by=sort_by,
        sort_order=sort_order,
        colis_id=colis_id,
        nouveau_statut=nouveau_statut,
    )
    return Page[HistoriqueStatutRead](
        items=[map_historique_statut_to_schema(item) for item in historiques],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{historique_id}", response_model=HistoriqueStatutRead)
def get_historique_statut(
    historique_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> HistoriqueStatutRead:
    return map_historique_statut_to_schema(
        historique_statut_service.get(db, historique_id)
    )