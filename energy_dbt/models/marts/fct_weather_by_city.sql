-- Gold fact table with hourly weather metrics per city (links to dim_locations via location_key)
WITH staged_weather AS (
    SELECT *
    FROM {{ ref('stg_weather_hourly') }}
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['country', 'location', 'hour_utc']) }} AS weather_city_hour_key,
    {{ dbt_utils.generate_surrogate_key(['country', 'location']) }}             AS location_key,
    country,
    location,
    location_role,
    hour_utc,
    hour_utc::date                                                              AS date_utc,
    EXTRACT(HOUR FROM hour_utc)::int                                            AS hour_of_day_utc,
    temp_c,
    wind_speed_100m_ms,
    solar_radiation_wm2,
    cloud_cover_pct
FROM staged_weather