"""Read-only access to the KerOfis database, shared by all the versions of the API."""
import os
import sqlite3
import sys
import unicodedata
from pathlib import Path

from fastapi import HTTPException

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "kerofis.db"

# print the SQL queries sent to the database : python -m app.main --debug-sql
# (or KEROFIS_DEBUG_SQL=1 when the application is started directly with uvicorn)
DEBUG_SQL_ENV = "KEROFIS_DEBUG_SQL"


def normalize(text: str | None) -> str | None:
    """Lower case and remove the accents of a text : `Kêriadenn` -> `keriadenn`."""
    if text is None:
        return None
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).lower()


def query_db(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Run a read-only query on the KerOfis database. The SQL function normalize() is available."""
    try:
        with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
            conn.row_factory = sqlite3.Row
            conn.create_function("normalize", 1, normalize, deterministic=True)
            if os.environ.get(DEBUG_SQL_ENV) == "1":
                # the callback gets the statement with its parameters already replaced
                conn.set_trace_callback(lambda statement: print(f"[SQL] {statement}", file=sys.stderr, flush=True))
            return conn.execute(sql, params).fetchall()
    except sqlite3.Error as error:
        raise HTTPException(status_code=503, detail=f"Database unavailable: {error}")
