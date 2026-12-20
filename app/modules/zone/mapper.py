from app.modules.zone.models import Zone
from app.modules.zone.schemas import ZoneRead


def map_zone_to_schema(zone: Zone) -> ZoneRead:
    return ZoneRead(
        id=zone.id,
        nom=zone.nom,
        code_postal=zone.code_postal,
    )