-- Step 1: Normalize 15-minute (DE/FR) and 1-hour (GR) data to hourly average MW per production_type
WITH hourly_by_type AS (
    SELECT
        country,
        hour_utc,
        production_type,
        {{ classify_energy_source('production_type') }} AS energy_category,
        AVG(generation_mw) AS avg_mw
    FROM {{ ref('stg_energy_generation') }}
    GROUP BY
        country,
        hour_utc,
        production_type
)

-- Step 2: Pivot hourly production types into 1 clean row per country and hour
SELECT
    country,
    hour_utc,

    -- Generation totals by macro category (MW)
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE energy_category = 'renewable'), 0), 2)
        AS renewable_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE energy_category = 'fossil'), 0), 2)
        AS fossil_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE energy_category = 'nuclear'), 0), 2)
        AS nuclear_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE energy_category = 'other_generation'), 0), 2)
        AS other_generation_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE energy_category IN ('renewable', 'fossil', 'nuclear', 'other_generation')), 0), 2)
        AS total_generation_mw,

    -- Key individual sources (to correlate directly with solar/wind weather hubs)
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE production_type = 'Solar'), 0), 2)
        AS solar_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE production_type IN ('Wind onshore', 'Wind offshore')), 0), 2)
        AS wind_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE production_type IN ('Hydro Run-of-River', 'Hydro water reservoir')), 0), 2)
        AS hydro_mw,
    ROUND(COALESCE(SUM(avg_mw) FILTER (WHERE production_type = 'Fossil gas'), 0), 2)
        AS gas_mw,

    -- System metrics (kept separate from generation)
    ROUND(SUM(avg_mw) FILTER (WHERE production_type = 'Load'), 2)
        AS load_mw,
    ROUND(SUM(avg_mw) FILTER (WHERE production_type = 'Cross border electricity trading'), 2)
        AS net_cross_border_mw,

    -- Safety check: should always be 0
    COUNT(*) FILTER (WHERE energy_category = 'unmapped')
        AS unmapped_count
FROM hourly_by_type
GROUP BY
    country,
    hour_utc