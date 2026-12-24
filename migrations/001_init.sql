BEGIN;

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

CREATE TABLE order_items (
    id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders (id),
    product  text NOT NULL,
    quantity int NOT NULL
);

CREATE INDEX order_items_order_id ON order_items (order_id);

COMMIT;
