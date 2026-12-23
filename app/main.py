"""KerOfis API : FastAPI application."""
import argparse
import os

from fastapi import APIRouter, FastAPI

from app import v1
from app.database import DEBUG_SQL_ENV

# Each version of the API is served under its own prefix : /kerofis/v1.0/, /kerofis/v1.1/...
# The version is the one of the API contract, not of the data (see kerofis_version in /infos/).
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def mount_version(version: str, *routers: APIRouter) -> None:
    """Serve one version of the API, with its own documentation, under /kerofis/v{version}/."""
    version_app = FastAPI(
        title="API KerOfis by OSM-Bzh",
        version=version,
        docs_url="/docs/",
        redoc_url="/redoc/",
        openapi_url="/openapi.json",
    )
    for router in routers:
        version_app.include_router(router)
    app.mount(f"/kerofis/v{version}", version_app)


mount_version("1.0", *v1.ROUTERS_V1_0)
# mount_version("1.1", *v1.ROUTERS_V1_1)


if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="Start the KerOfis API.")
    parser.add_argument("--port", type=int, default=80)
    parser.add_argument("--reload", action="store_true", help="restart the server when the code changes")
    parser.add_argument("--debug-sql", action="store_true", help="print the SQL queries in the console")
    args = parser.parse_args()

    if args.debug_sql:
        # an environment variable is inherited by the process restarted by --reload
        os.environ[DEBUG_SQL_ENV] = "1"
    uvicorn.run("app.main:app", port=args.port, reload=args.reload)
