CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id INT, name TEXT, phone TEXT, address TEXT, area TEXT,
    membership_type TEXT, created_at TIMESTAMP, updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gold.dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id INT, name TEXT, phone TEXT, address TEXT, area TEXT,
    membership_type TEXT,
    valid_from TIMESTAMP, valid_to TIMESTAMP, is_current BOOLEAN
);