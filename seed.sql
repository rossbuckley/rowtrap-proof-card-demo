-- Test data: 25 customers with one order each, and 3 items per order
INSERT INTO customers (id, name)
SELECT n, 'customer-' || n FROM generate_series(1001, 1025) AS n
ON CONFLICT DO NOTHING;

INSERT INTO orders (id, customer, customer_id, total_cents)
SELECT id, name, id, id * 10 FROM customers
ON CONFLICT DO NOTHING;

INSERT INTO order_items (order_id, product, quantity)
SELECT o.id, 'product-' || p, p FROM orders o, generate_series(1, 3) AS p
WHERE NOT EXISTS (SELECT FROM order_items);
