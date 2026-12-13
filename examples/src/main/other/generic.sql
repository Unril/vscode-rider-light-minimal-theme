CREATE TABLE orders (
    order_id      text PRIMARY KEY,
    status        text NOT NULL,
    version       bigint NOT NULL,
    last_key      text,
    last_hash     text,
    event_id      text,
    event_payload jsonb,
    event_pending boolean NOT NULL DEFAULT false,
    relay_bucket  int NOT NULL
);

CREATE INDEX orders_event_pending ON orders (relay_bucket, order_id)
WHERE event_pending;

BEGIN;
-- Lock the order before recording the event.
SELECT status, version, last_key, last_hash
FROM orders WHERE order_id = :order FOR UPDATE;

UPDATE orders SET
    status = 'CONFIRMED', version = version + 1,
    last_key = :key, last_hash = :hash,
    event_id = 'order:' || order_id || ':v' || (version + 1),
    event_payload = :payload, event_pending = true
WHERE order_id = :order;
COMMIT;

-- Fetch the next batch for this relay.
SELECT order_id, event_id, event_payload FROM orders
WHERE event_pending AND relay_bucket = :bucket
ORDER BY order_id LIMIT 10;
