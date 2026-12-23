"""Versions 1.x of the API : the list of the routers of each version."""
from app.v1 import general, municipalities, search

COMMON_ROUTERS = [general.common_router, municipalities.router, search.router]

ROUTERS_V1_0 = [*COMMON_ROUTERS, general.router_v1_0]
# ROUTERS_V1_1 = [*COMMON_ROUTERS, general.router_v1_1]
