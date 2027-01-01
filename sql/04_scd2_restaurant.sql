-- name and cuisine: just overwrite (Type 1)
UPDATE gold.dim_restaurant d SET name = s.name, cuisine = s.cuisine
FROM staging.restaurants s
WHERE d.restaurant_id = s.restaurant_id;

-- close the old row if something important changed
UPDATE gold.dim_restaurant d SET valid_to = s.updated_at, is_current = FALSE
FROM staging.restaurants s
WHERE d.restaurant_id = s.restaurant_id AND d.is_current
  AND (d.area, d.commission_rate, d.rating_tier)
      IS DISTINCT FROM (s.area, s.commission_rate, s.rating_tier);

-- add a row for new or changed restaurants
INSERT INTO gold.dim_restaurant
    (restaurant_id, name, area, cuisine, commission_rate, rating_tier,
     valid_from, valid_to, is_current)
SELECT s.restaurant_id, s.name, s.area, s.cuisine, s.commission_rate, s.rating_tier,
       CASE WHEN EXISTS (SELECT 1 FROM gold.dim_restaurant o
                         WHERE o.restaurant_id = s.restaurant_id)
            THEN s.updated_at ELSE s.created_at END,
       '9999-12-31', TRUE
FROM staging.restaurants s
WHERE NOT EXISTS (SELECT 1 FROM gold.dim_restaurant d
                  WHERE d.restaurant_id = s.restaurant_id AND d.is_current);