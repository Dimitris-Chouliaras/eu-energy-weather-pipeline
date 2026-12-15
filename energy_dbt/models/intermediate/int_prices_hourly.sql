-- Aggregate 15-minute electricity prices to hourly grain per country
WITH staged_prices AS (
    SELECT *
    FROM {{ ref('stg_energy_prices') }}
)

SELECT
    country,
    hour_utc,
    ROUND(AVG(price_eur_mwh), 2) AS avg_price_eur_mwh,
    MIN(price_eur_mwh)           AS min_price_eur_mwh,
    MAX(price_eur_mwh)           AS max_price_eur_mwh,
    COUNT(*)                     AS intervals_count
FROM staged_prices
GROUP BY
    country,
    hour_utc