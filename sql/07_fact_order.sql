CREATE TABLE IF NOT EXISTS gold.fact_order (
    order_id TEXT PRIMARY KEY, restaurant_key INT, customer_key INT,
    amount INT, commission NUMERIC(10,2), status TEXT,
    placed_at TIMESTAMP, ready_at TIMESTAMP, picked_up_at TIMESTAMP,
    delivered_at TIMESTAMP, is_late BOOLEAN
);

-- rebuild every time, so there are never duplicates
TRUNCATE gold.fact_order;

INSERT INTO gold.fact_order
WITH o AS (   -- join all messages of one order into one row
    SELECT order_id,
           MAX(customer_id) AS customer_id,
           MAX(restaurant_id) AS restaurant_id,
           MAX(amount) AS amount,
           MAX(promised_time) AS promised_time,
           MAX(event_time) FILTER (WHERE event_type = 'placed') AS placed_at,
           MAX(event_time) FILTER (WHERE event_type = 'ready_for_pickup') AS ready_at,
           MAX(event_time) FILTER (WHERE event_type = 'picked_up') AS picked_up_at,
           MAX(event_time) FILTER (WHERE event_type = 'delivered') AS delivered_at,
           MAX(event_time) FILTER (WHERE event_type = 'cancelled') AS cancelled_at
    FROM staging.order_events
    GROUP BY order_id
)
SELECT o.order_id, r.restaurant_key, c.customer_key, o.amount,
       CASE WHEN o.delivered_at IS NOT NULL
            THEN o.amount * r.commission_rate / 100 ELSE 0 END,
       CASE WHEN o.cancelled_at IS NOT NULL THEN 'cancelled'
            WHEN o.delivered_at IS NOT NULL THEN 'delivered'
            ELSE 'in_progress' END,
       o.placed_at, o.ready_at, o.picked_up_at, o.delivered_at,
       o.delivered_at > o.promised_time
FROM o
LEFT JOIN gold.dim_restaurant r ON r.restaurant_id = o.restaurant_id
     AND o.placed_at >= r.valid_from AND o.placed_at < r.valid_to
LEFT JOIN gold.dim_customer c ON c.customer_id = o.customer_id
     AND o.placed_at >= c.valid_from AND o.placed_at < c.valid_to
WHERE o.placed_at IS NOT NULL;