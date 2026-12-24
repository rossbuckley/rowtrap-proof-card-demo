import os

import psycopg
from psycopg.rows import dict_row

from app import app, get_orders_for_customer


def test_list_orders():
    orders = app.test_client().get("/orders").get_json()
    assert [order["id"] for order in orders] == list(range(1025, 1015, -1))


def test_get_orders_for_customer():
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        assert get_orders_for_customer(conn, 1001) == [{"id": 1001, "total_cents": 10010}]
        assert get_orders_for_customer(conn, 9999) == []
