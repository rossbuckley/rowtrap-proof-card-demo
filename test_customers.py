from app import app


def test_list_customers():
    customers = app.test_client().get("/customers").get_json()
    assert customers == [
        {"id": n, "name": f"customer-{n}", "orders": [{"id": n, "total_cents": n * 10}]}
        for n in range(1025, 1015, -1)
    ]
