WITH raw_prices AS (
    SELECT *
    FROM {{ source('bronze', 'energy_prices') }}
)

SELECT
    TRIM(UPPER(country))                     AS country,
    timestamp_utc::timestamptz               AS timestamp_utc,
    DATE_TRUNC('hour', timestamp_utc)        AS hour_utc,
    price_eur_mwh::numeric(10, 2)            AS price_eur_mwh,
    source,
    ingested_at
FROM raw_prices