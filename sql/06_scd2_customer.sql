-- name and phone: just overwrite
UPDATE gold.dim_customer d SET name = s.name, phone = s.phone
FROM staging.customers s WHERE d.customer_id = s.customer_id;

-- close the old row
UPDATE gold.dim_customer d SET valid_to = s.updated_at, is_current = FALSE
FROM staging.customers s
WHERE d.customer_id = s.customer_id AND d.is_current
  AND (d.address, d.area, d.membership_type)
      IS DISTINCT FROM (s.address, s.area, s.membership_type);

-- add new rows
INSERT INTO gold.dim_customer
    (customer_id, name, phone, address, area, membership_type,
     valid_from, valid_to, is_current)
SELECT s.customer_id, s.name, s.phone, s.address, s.area, s.membership_type,
       CASE WHEN EXISTS (SELECT 1 FROM gold.dim_customer o
                         WHERE o.customer_id = s.customer_id)
            THEN s.updated_at ELSE s.created_at END,
       '9999-12-31', TRUE
FROM staging.customers s
WHERE NOT EXISTS (SELECT 1 FROM gold.dim_customer d
                  WHERE d.customer_id = s.customer_id AND d.is_current);