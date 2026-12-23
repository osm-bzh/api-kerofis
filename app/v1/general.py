"""General routes of the API 1.x : welcome and information about the data."""
from fastapi import APIRouter, HTTPException

from app.database import query_db


# the same in all the versions 1.x
common_router = APIRouter()
# specific to one version
router_v1_0 = APIRouter()
# router_v1_1 = APIRouter()


@common_router.get("/")
def index() -> dict:
    return {"name": "API KerOfis by OSM-Bzh"}

# v1.0 route if needed
# @router_v1_0.get("/infos/")
@common_router.get("/infos/")
def infos() -> dict:
    """General information about the data : licence, attribution and all the rows of the infos table."""
    rows = query_db("SELECT key, value FROM infos ORDER BY key")
    if not rows:
        raise HTTPException(status_code=503, detail="Database is empty")

    return {
        "attribution_br": "KerOfis gant osm-bzh",
        "attribution_fr": "KerOfis par osm-bzh",
        "attribution_en": "KerOfis by osm-bzh",
        "name_br": "Roadennoù KerOfis eus Ofis Publik ar Brezhoneg, pourvezet gant OpenStreetMap e brezhoneg",
        "name_fr": "Données KerOfis de l'Office Public de la Langue Bretonne, fournies par OpenStreetMap e brezhoneg",
        "name_en": "KerOfis data from the Public Office for the Breton Language, provided by OpenStreetMap e brezhoneg",
        "data_licence": "Open Database License (ODbL) v1.0",
        # each row of the infos table is a key of the response
        **{row["key"]: row["value"] for row in rows},
    }


# version 1.1 : /infos/ has one more field, and /types/ is a new route

#
# @router_v1_1.get("/infos/")
# def infos_v1_1() -> dict:
#     """Same information as the version 1.0, plus the version of the API."""
#     return {**infos(), "api_version": "1.1"}
#
#
# @router_v1_1.get("/types/")
# def toponym_types() -> list[dict]:
#     """List of the types of toponyms : breton name and french name."""
#     rows = query_db("SELECT type_br, type_fr FROM toponyms_types ORDER BY type_br COLLATE NOCASE")
#     return [dict(row) for row in rows]
