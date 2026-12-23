"""Routes of the municipalities, API 1.x."""
from fastapi import APIRouter, HTTPException

from app.database import query_db


router = APIRouter()


@router.get("/municipalities/")
def municipalities() -> list[dict]:
    """List of all the municipalities : INSEE code, breton name and french name."""
    rows = query_db("SELECT insee, name_br, name_fr, nb_toponyms FROM municipalities")
    return [dict(row) for row in rows]


def get_municipality_infos(insee: str) -> dict | None:
    """General information about a municipality, None if the code is not a municipality."""
    rows = query_db(
        "SELECT insee, name_br, name_fr, nb_toponyms FROM municipalities WHERE insee = ?",
        (insee,),
    )
    return dict(rows[0]) if rows else None


def get_municipality_statistics(insee: str) -> list[dict]:
    """Number of toponyms per type for a municipality."""
    rows = query_db(
        "SELECT insee, type_br, type_fr, count FROM stats_municipality_type_of_toponyms WHERE insee = ?",
        (insee,),
    )
    return [dict(row) for row in rows]


def get_municipality_toponyms(insee: str) -> list[dict]:
    """All the toponyms of a municipality, sorted by name."""
    rows = query_db(
        "SELECT id, insee, type_br, name_br, type_fr, name_fr "
        "FROM toponyms WHERE insee = ? ORDER BY name_br COLLATE NOCASE, id",
        (insee,),
    )
    return [dict(row) for row in rows]


def not_found(insee: str) -> HTTPException:
    return HTTPException(status_code=404, detail=f"No toponym for INSEE code {insee}")


@router.get("/municipality/{insee}/")
def municipality(insee: str) -> dict:
    """Infos, statistics and all the toponyms of one municipality, from its INSEE code."""
    toponyms = get_municipality_toponyms(insee)
    if not toponyms:
        raise not_found(insee)

    return {
        "infos": get_municipality_infos(insee),
        "statistics": get_municipality_statistics(insee),
        "toponyms": toponyms,
    }


@router.get("/municipality/{insee}/infos/")
def municipality_infos(insee: str) -> dict:
    """General information about one municipality : INSEE code, names and number of toponyms."""
    infos = get_municipality_infos(insee)
    if infos is None:
        raise not_found(insee)
    return infos


@router.get("/municipality/{insee}/statistics/")
def municipality_statistics(insee: str) -> list[dict]:
    """Number of toponyms per type for one municipality."""
    statistics = get_municipality_statistics(insee)
    if not statistics:
        raise not_found(insee)
    return statistics


@router.get("/municipality/{insee}/toponyms/")
def municipality_toponyms(insee: str) -> list[dict]:
    """All the toponyms of one municipality."""
    toponyms = get_municipality_toponyms(insee)
    if not toponyms:
        raise not_found(insee)
    return toponyms
