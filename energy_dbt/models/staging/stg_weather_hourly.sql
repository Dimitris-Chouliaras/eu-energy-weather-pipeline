WITH raw_weather AS (
    SELECT *
    FROM {{ source('bronze', 'weather_hourly') }}
),

locations AS (
    SELECT *
    FROM {{ ref('weather_locations') }}
)

SELECT
    TRIM(UPPER(w.country))                   AS country,
    TRIM(w.location)                         AS location,
    l.location_role,
    l.latitude::numeric(8, 4)                AS latitude,
    l.longitude::numeric(8, 4)               AS longitude,
    w.timestamp_utc::timestamptz             AS timestamp_utc,
    DATE_TRUNC('hour', w.timestamp_utc)      AS hour_utc,
    w.temperature_2m::numeric(6, 2)          AS temp_c,
    w.wind_speed_100m::numeric(6, 2)         AS wind_speed_100m_ms,
    w.shortwave_radiation::numeric(8, 2)     AS solar_radiation_wm2,
    w.cloud_cover::numeric(5, 2)             AS cloud_cover_pct,
    w.source,
    w.ingested_at
FROM raw_weather w
LEFT JOIN locations l
  ON TRIM(UPPER(w.country)) = l.country
 AND TRIM(w.location)       = l.location