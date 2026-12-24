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
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row) as db:
        orders = db.execute("SELECT id, customer FROM orders ORDER BY id ASC LIMIT 10").fetchall()
        for order in orders:
            order["items"] = db.execute(
                "SELECT product, quantity FROM order_items WHERE order_id = %s",
                (order["id"],),
            ).fetchall()
    return jsonify(orders)
