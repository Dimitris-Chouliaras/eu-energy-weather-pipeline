-- Gold dimension table for the 9 strategic European weather monitoring hubs
WITH locations AS (
    SELECT *
    FROM {{ ref('weather_locations') }}
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['country', 'location']) }} AS location_key,
    country,
    CASE country
        WHEN 'GR' THEN 'Greece'
        WHEN 'DE' THEN 'Germany'
        WHEN 'FR' THEN 'France'
        ELSE country
    END AS country_name,
    location,
    location_role,
    CASE location_role
        WHEN 'demand_hub' THEN 'Major Population & Demand Center'
        WHEN 'solar_hub'  THEN 'Key Solar Generation Region'
        WHEN 'wind_hub'   THEN 'Key Wind Generation Region'
        ELSE location_role
    END AS role_description,
    latitude::numeric(8, 4)  AS latitude,
    longitude::numeric(8, 4) AS longitude
FROM locations