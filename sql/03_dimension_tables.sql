CREATE SCHEMA IF NOT EXISTS staging;  -- temporary copy
CREATE SCHEMA IF NOT EXISTS gold;     -- report tables

CREATE TABLE IF NOT EXISTS staging.restaurants (
    restaurant_id INT, name TEXT, area TEXT, cuisine TEXT,
    commission_rate NUMERIC(5,2), rating_tier TEXT,
    created_at TIMESTAMP, updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gold.dim_restaurant (
    restaurant_key SERIAL PRIMARY KEY,  -- one number per version
    restaurant_id INT, name TEXT, area TEXT, cuisine TEXT,
    commission_rate NUMERIC(5,2), rating_tier TEXT,
    valid_from TIMESTAMP, valid_to TIMESTAMP, is_current BOOLEAN
);