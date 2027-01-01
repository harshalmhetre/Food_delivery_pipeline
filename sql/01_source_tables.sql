CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id   SERIAL PRIMARY KEY,   -- number given automatically
    name            TEXT,
    area            TEXT,
    cuisine         TEXT,
    commission_rate NUMERIC(5,2),         -- example: 18.00 percent
    rating_tier     TEXT,
    created_at      TIMESTAMP DEFAULT now(),
    updated_at      TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id     SERIAL PRIMARY KEY,
    name            TEXT,
    phone           TEXT,
    address         TEXT,
    area            TEXT,
    membership_type TEXT,
    created_at      TIMESTAMP DEFAULT now(),
    updated_at      TIMESTAMP DEFAULT now()
);