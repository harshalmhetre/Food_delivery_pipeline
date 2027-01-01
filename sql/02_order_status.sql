CREATE SCHEMA IF NOT EXISTS ops;  -- a folder for working tables

CREATE TABLE IF NOT EXISTS ops.order_current_status (
    order_id   TEXT PRIMARY KEY,
    status     TEXT,
    stage_no   INT,   -- bigger number means further ahead
    area       TEXT,
    updated_at TIMESTAMPTZ
);