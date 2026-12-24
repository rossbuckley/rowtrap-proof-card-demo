CREATE TABLE customers (
    id   bigint PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE orders (
    id          bigint PRIMARY KEY,
    customer    text NOT NULL,
    customer_id bigint NOT NULL REFERENCES customers (id),
    total_cents integer NOT NULL
);

CREATE INDEX orders_customer_id ON orders (customer_id);

CREATE TABLE order_items (
    id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders (id),
    product  text NOT NULL,
    quantity int NOT NULL
);

CREATE INDEX order_items_order_id ON order_items (order_id);

-- 25 orders with 3 items each
INSERT INTO customers (id, name)
SELECT n, 'customer-' || n FROM generate_series(1001, 1025) AS n;

INSERT INTO orders (id, customer, customer_id, total_cents)
SELECT id, name, id, id * 10 FROM customers;

INSERT INTO order_items (order_id, product, quantity)
SELECT o.id, 'product-' || p, p FROM orders o, generate_series(1, 3) AS p;
