import os
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql

from app import app


def test_customer_order_index_migration():
    migration = Path(__file__).with_name("migrations") / "002_orders_customer_id.sql"
    schema = f"test_index_{uuid4().hex}"
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
        db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            db.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            db.execute("CREATE TABLE orders (customer_id bigint NOT NULL)")
            db.execute(migration.read_text())
            assert db.execute(
                """
                SELECT indisvalid, indnkeyatts, pg_get_indexdef(indexrelid, 1, true)
                FROM pg_index
                WHERE indexrelid = 'orders_customer_id'::regclass
                """
            ).fetchone() == (True, 1, "customer_id")
        finally:
            db.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def test_list_customers():
    response = app.test_client().get("/customers")
    assert response.status_code == 200
    assert response.get_json() == [
        {
            "id": customer_id,
            "name": f"customer-{customer_id}",
            "orders": [{"id": customer_id, "total_cents": customer_id * 10}],
        }
        for customer_id in range(1025, 1015, -1)
    ]


@pytest.mark.parametrize(
    ("customers", "orders", "expected"),
    [
        (
            [{"id": 2, "name": "two"}, {"id": 1, "name": "one"}],
            [
                {"customer_id": 2, "id": 3, "total_cents": 30},
                {"customer_id": 2, "id": 5, "total_cents": 50},
            ],
            [
                {"id": 2, "name": "two", "orders": [
                    {"id": 3, "total_cents": 30},
                    {"id": 5, "total_cents": 50},
                ]},
                {"id": 1, "name": "one", "orders": []},
            ],
        ),
        ([], [], []),
    ],
)
def test_list_customers_batches_orders(monkeypatch, customers, orders, expected):
    db = MagicMock()
    db.execute.side_effect = [
        MagicMock(fetchall=MagicMock(return_value=customers)),
        MagicMock(fetchall=MagicMock(return_value=orders)),
    ]
    connection = MagicMock()
    connection.__enter__.return_value = db
    monkeypatch.setattr("app.psycopg.connect", lambda *args, **kwargs: connection)

    response = app.test_client().get("/customers")

    assert response.status_code == 200
    assert response.get_json() == expected
    assert db.execute.call_count == 2
    query, parameters = db.execute.call_args_list[1].args
    assert "customer_id = ANY(%s)" in query
    assert parameters == ([customer["id"] for customer in customers],)
