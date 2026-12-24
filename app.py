import os

import psycopg
from flask import Flask, jsonify
from psycopg.rows import dict_row

app = Flask(__name__)


def get_orders_for_customer(conn, customer_id):
    return conn.execute(
        "SELECT id, total_cents FROM orders WHERE customer_id = %s ORDER BY id",
        (customer_id,),
    ).fetchall()


@app.get("/orders")
def list_orders():
    """The 10 newest orders."""
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row) as db:
        orders = db.execute("SELECT id, customer FROM orders ORDER BY id DESC LIMIT 10").fetchall()
    return jsonify(orders)
