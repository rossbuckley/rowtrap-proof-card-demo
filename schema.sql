CREATE TABLE orders (
    id       bigint PRIMARY KEY,
    customer text NOT NULL
);

CREATE TABLE order_items (
    id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders (id),
    product  text NOT NULL,
    quantity int NOT NULL
);

CREATE INDEX order_items_order_id ON order_items (order_id);

-- 25 orders with 3 items each
INSERT INTO orders (id, customer)
SELECT n, 'customer-' || n FROM generate_series(1001, 1025) AS n;

INSERT INTO order_items (order_id, product, quantity)
SELECT o.id, 'product-' || p, p FROM orders o, generate_series(1, 3) AS p;
