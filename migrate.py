"""Applies the migrations that the database doesn't have yet, in order.

Usage: python migrate.py [directory]
"""

import os
import subprocess
import sys
from pathlib import Path

import psycopg

url = os.environ["DATABASE_URL"]
directory = Path(sys.argv[1] if len(sys.argv) > 1 else "migrations")

with psycopg.connect(url, autocommit=True) as db:
    db.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name text PRIMARY KEY)")
    applied = {name for (name,) in db.execute("SELECT name FROM schema_migrations")}
    for path in sorted(directory.glob("*.sql")):
        if path.name in applied:
            continue
        print(f"Applying {path.name}", flush=True)
        # psql sends one statement at a time, so CREATE INDEX CONCURRENTLY works.
        # A migration that needs a transaction has its own BEGIN and COMMIT.
        subprocess.run(["psql", url, "-Xq", "-v", "ON_ERROR_STOP=1", "-f", path], check=True)
        db.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,))
