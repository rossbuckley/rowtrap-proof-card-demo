import os

import psycopg
from flask import Flask, jsonify
from psycopg.rows import dict_row

app = Flask(__name__)


@app.get("/orders")
def list_orders():
    """The 10 newest orders, with their items."""
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row) as db:
        orders = db.execute("SELECT id, customer FROM orders ORDER BY id DESC LIMIT 10").fetchall()
        items = db.execute(
            "SELECT order_id, product, quantity FROM order_items WHERE order_id = ANY(%s)",
            ([order["id"] for order in orders],),
        ).fetchall()
    for order in orders:
        order["items"] = [item for item in items if item["order_id"] == order["id"]]
    return jsonify(orders)
