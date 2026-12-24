from app import app


def test_list_orders():
    orders = app.test_client().get("/orders").get_json()
    assert [order["id"] for order in orders] == list(range(1025, 1015, -1))
