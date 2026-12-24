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


@app.get("/customers")
def list_customers():
    """The 10 newest customers and their orders."""
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row) as db:
        customers = db.execute("SELECT id, name FROM customers ORDER BY id DESC LIMIT 10").fetchall()
        orders = db.execute(
            "SELECT customer_id, id, total_cents FROM orders WHERE customer_id = ANY(%s) ORDER BY id",
            ([customer["id"] for customer in customers],),
        ).fetchall()
        orders_by_customer = {customer["id"]: [] for customer in customers}
        for order in orders:
            orders_by_customer[order.pop("customer_id")].append(order)
        for customer in customers:
            customer["orders"] = orders_by_customer[customer["id"]]
    return jsonify(customers)
