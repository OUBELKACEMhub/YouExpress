from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.common.pagination import Page, PaginationParams, pagination_params
from app.core.dependencies import DbSession
from app.modules.zone.mapper import map_zone_to_schema
from app.modules.zone.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zone.service import ZoneService


router = APIRouter(prefix="/zones", tags=["Zones"])
zone_service = ZoneService()


@router.post(
    "",
    response_model=ZoneRead,
    status_code=status.HTTP_201_CREATED,
)
def create_zone(data: ZoneCreate, db: DbSession) -> ZoneRead:
    zone = zone_service.create(db, data)
    return map_zone_to_schema(zone)


@router.get("", response_model=Page[ZoneRead])
def list_zones(
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends(pagination_params)],
    sort_by: Literal["id", "nom", "code_postal"] = "nom",
    sort_order: Literal["asc", "desc"] = "asc",
    nom: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    code_postal: Annotated[str | None, Query(min_length=1, max_length=10)] = None,
) -> Page[ZoneRead]:
    zones, total = zone_service.list(
        db,
        offset=pagination.offset,
        limit=pagination.size,
        sort_by=sort_by,
        sort_order=sort_order,
        nom=nom,
        code_postal=code_postal,
    )
    return Page[ZoneRead](
        items=[map_zone_to_schema(zone) for zone in zones],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


@router.get("/{zone_id}", response_model=ZoneRead)
def get_zone(
    zone_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ZoneRead:
    return map_zone_to_schema(zone_service.get(db, zone_id))


@router.put("/{zone_id}", response_model=ZoneRead)
def update_zone(
    data: ZoneUpdate,
    zone_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> ZoneRead:
    zone = zone_service.update(db, zone_id, data)
    return map_zone_to_schema(zone)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_zone(
    zone_id: Annotated[int, Path(gt=0)],
    db: DbSession,
) -> Response:
    zone_service.delete(db, zone_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)