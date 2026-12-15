WITH raw_generation AS (
    SELECT *
    FROM {{ source('bronze', 'energy_generation') }}
)

SELECT
    TRIM(UPPER(country))                     AS country,
    timestamp_utc::timestamptz               AS timestamp_utc,
    DATE_TRUNC('hour', timestamp_utc)        AS hour_utc,
    TRIM(production_type)                    AS production_type,
    value_mw::numeric(12, 2)                 AS generation_mw,
    source,
    ingested_at
FROM raw_generation