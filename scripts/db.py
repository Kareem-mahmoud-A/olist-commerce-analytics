#!/usr/bin/env python3
"""Start (or reuse) a local PostgreSQL cluster without Docker.

Uses the `pgserver` package, which ships PostgreSQL binaries in a wheel
(Linux, macOS and Windows). The cluster lives in .pgdata/ and survives
restarts, so `python scripts/db.py up` is all a fresh machine needs.

    python scripts/db.py up      # start (or reuse) and print the DSN
    python scripts/db.py env     # start and write .env (DATABASE_URL + DBT_*)
    python scripts/db.py psql    # open psql on the project database
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pgserver

ROOT = Path(__file__).resolve().parent.parent
# The cluster is disposable: it is rebuilt from data/raw by `make ingest`.
# It lives outside the repo by default because PostgreSQL requires 0700 on the
# data directory and some mounted volumes cannot hold POSIX permissions.
DATA = Path(os.environ.get("PGDATA_DIR", Path(tempfile.gettempdir()) / "olist-pgdata"))
DB = os.environ.get("PGDATABASE", "olist")


def server():
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if DATA.exists():
        os.chmod(DATA, 0o700)
    # cleanup_mode=None: keep the server running after this script exits
    srv = pgserver.get_server(str(DATA), cleanup_mode=None)
    srv.psql(f"SELECT 1")  # forces startup
    return srv


def ensure_database(srv) -> None:
    exists = srv.psql(f"SELECT 1 FROM pg_database WHERE datname = '{DB}'").strip()
    if "1 row" not in exists:
        srv.psql(f'CREATE DATABASE "{DB}"')


def dsn() -> str:
    return f"postgresql://postgres:@/{DB}?host={DATA}"


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "up"
    srv = server()
    ensure_database(srv)
    if cmd == "up":
        print(dsn())
        return 0
    if cmd == "env":
        env = ROOT / ".env"
        env.write_text(
            "\n".join([
                f"DATABASE_URL={dsn()}",
                f"DBT_HOST={DATA}",
                "DBT_PORT=5432",
                "DBT_USER=postgres",
                "DBT_PASSWORD=",
                f"DBT_DBNAME={DB}",
                "DBT_SCHEMA=olist",
                "",
            ])
        )
        print(f"wrote {env}")
        print(dsn())
        return 0
    if cmd == "psql":
        return subprocess.call(["psql", dsn()])
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
