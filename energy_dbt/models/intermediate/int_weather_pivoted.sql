-- Pivot 3 strategic weather locations per country into 1 hourly row per country
WITH staged_weather AS (
    SELECT *
    FROM {{ ref('stg_weather_hourly') }}
)

SELECT
    country,
    hour_utc,

    -- Demand hub (temperature drives heating/cooling electricity demand)
    ROUND(AVG(temp_c) FILTER (WHERE location_role = 'demand_hub'), 2)
        AS demand_temp_c,

    -- Solar hub (radiation and cloud cover drive PV generation)
    ROUND(AVG(solar_radiation_wm2) FILTER (WHERE location_role = 'solar_hub'), 2)
        AS solar_hub_radiation_wm2,
    ROUND(AVG(cloud_cover_pct) FILTER (WHERE location_role = 'solar_hub'), 2)
        AS solar_hub_cloud_cover_pct,

    -- Wind hub (wind speed at 100m turbine hub height drives wind generation)
    ROUND(AVG(wind_speed_100m_ms) FILTER (WHERE location_role = 'wind_hub'), 2)
        AS wind_hub_speed_100m_ms,

    -- Overall country average temperature across all monitored hubs
    ROUND(AVG(temp_c), 2)
        AS avg_country_temp_c,

    -- Data completeness check (should be 3 cities per country-hour)
    COUNT(*) AS locations_count
FROM staged_weather
GROUP BY
    country,
    hour_utc