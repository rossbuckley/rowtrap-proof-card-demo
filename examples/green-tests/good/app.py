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
        orders = db.execute("SELECT id, customer FROM orders ORDER BY id DESC LIMIT 10").fetchall()
        items = db.execute(
            "SELECT order_id, product, quantity FROM order_items WHERE order_id = ANY(%s)",
            ([order["id"] for order in orders],),
        ).fetchall()
        by_order = {order["id"]: [] for order in orders}
        for item in items:
            by_order[item["order_id"]].append(
                {"product": item["product"], "quantity": item["quantity"]}
            )
        for order in orders:
            order["items"] = by_order[order["id"]]
    return jsonify(orders)
