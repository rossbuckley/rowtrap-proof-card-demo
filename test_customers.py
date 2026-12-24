import os
from pathlib import Path
from uuid import uuid4

import psycopg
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
