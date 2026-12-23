"""Search routes of the API 1.x."""
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query

from app.database import normalize, query_db


router = APIRouter()


def like_pattern(text: str, prefix_only: bool = False) -> str:
    """LIKE pattern matching a text, with the LIKE wildcards of the text escaped (ESCAPE '\\')."""
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"{escaped}%" if prefix_only else f"%{escaped}%"


# search criteria must have at least 2 characters
SearchText = Annotated[str | None, Query(min_length=2)]


def add_like_condition(
    conditions: list[str], params: list, column: str, value: str | None, prefix_only: bool = False
) -> None:
    """Add a LIKE condition on a column to a search, if the criterion is given."""
    if value is not None:
        conditions.append(f"{column} LIKE ? ESCAPE '\\'")
        params.append(like_pattern(value, prefix_only))


@router.get("/search/municipalities/")
def search_municipalities(
    insee: SearchText = None,
    name_br: SearchText = None,
    name_fr: SearchText = None,
    sort: Literal["insee", "name_br", "name_fr"] = "name_br",
) -> dict:
    """Search municipalities. At least one criterion is required, several are combined (AND).

    - insee : the INSEE code starts with the value (`29` : the whole department)
    - name_br : the breton name contains the value
    - name_fr : the french name contains the value
    - sort : the sort criterion : insee, name_br or name_fr (default : name_br)

    The response gives the number of municipalities found, then the list of the municipalities.
    """
    conditions = []
    params = []
    add_like_condition(conditions, params, "insee", insee, prefix_only=True)
    add_like_condition(conditions, params, "name_br", name_br)
    add_like_condition(conditions, params, "name_fr", name_fr)
    if not conditions:
        raise HTTPException(
            status_code=422, detail="At least one search criterion is required : insee, name_br or name_fr"
        )

    rows = query_db(
        "SELECT insee, name_br, name_fr, nb_toponyms FROM municipalities WHERE "
        + " AND ".join(conditions)
        + f" ORDER BY {sort} COLLATE NOCASE, insee",
        tuple(params),
    )
    municipalities = [dict(row) for row in rows]
    return {"count": len(municipalities), "municipalities": municipalities}


@router.get("/search/toponyms/")
def search_toponyms(
    insee: SearchText = None,
    name_br: SearchText = None,
    name_fr: SearchText = None,
    type: SearchText = None,
    sort: Literal["insee", "name_br", "name_fr"] = "name_br",
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    """Search toponyms. At least one criterion is required, several are combined (AND).

    - insee : the INSEE code starts with the value (`29` : the whole department)
    - name_br : the breton name contains the value
    - name_fr : the french name contains the value
    - type : the breton type of toponym is the value, in lower case without accents (`keriadenn`)
    - sort : the sort criterion : insee, name_br or name_fr (default : name_br)
    - limit, offset : pagination (default : 100 toponyms from the first one, 1000 at most)

    The response gives the total number of toponyms found (whatever the pagination),
    then the list of the toponyms of the requested page.
    """
    conditions = []
    params = []
    add_like_condition(conditions, params, "insee", insee, prefix_only=True)
    add_like_condition(conditions, params, "name_br", name_br)
    add_like_condition(conditions, params, "name_fr", name_fr)
    if type is not None:
        conditions.append("normalize(type_br) = ?")
        params.append(normalize(type))
    if not conditions:
        raise HTTPException(
            status_code=422, detail="At least one search criterion is required : insee, name_br, name_fr or type"
        )

    where = " AND ".join(conditions)
    count = query_db(f"SELECT count(*) FROM toponyms WHERE {where}", tuple(params))[0][0]
    rows = query_db(
        "SELECT id, insee, type_br, name_br, type_fr, name_fr "
        f"FROM toponyms WHERE {where} "
        f"ORDER BY {sort} COLLATE NOCASE, id LIMIT ? OFFSET ?",
        (*params, limit, offset),
    )
    return {"count": count, "toponyms": [dict(row) for row in rows]}
