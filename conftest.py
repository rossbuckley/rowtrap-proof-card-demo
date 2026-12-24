import os
from pathlib import Path

import psycopg
import pytest


@pytest.fixture(scope="session", autouse=True)
def test_data():
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute(Path(__file__).with_name("seed.sql").read_text())
