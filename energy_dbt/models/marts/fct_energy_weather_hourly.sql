-- Gold fact table combining hourly electricity prices, generation mix, and pivoted weather per country
WITH prices AS (
    SELECT *
    FROM {{ ref('int_prices_hourly') }}
),

generation AS (
    SELECT *
    FROM {{ ref('int_generation_hourly') }}
),

weather AS (
    SELECT *
    FROM {{ ref('int_weather_pivoted') }}
),

joined AS (
    SELECT
        {{ dbt_utils.generate_surrogate_key(['p.country', 'p.hour_utc']) }} AS energy_weather_key,
        p.country,
        p.hour_utc,
        p.hour_utc::date                                                    AS date_utc,
        EXTRACT(HOUR FROM p.hour_utc)::int                                  AS hour_of_day_utc,
        EXTRACT(ISODOW FROM p.hour_utc)::int IN (6, 7)                      AS is_weekend,

        -- Electricity price metrics (EUR/MWh)
        p.avg_price_eur_mwh,
        p.min_price_eur_mwh,
        p.max_price_eur_mwh,
        (p.avg_price_eur_mwh < 0)                                           AS is_negative_price,

        -- Generation mix and system metrics (MW)
        g.total_generation_mw,
        g.renewable_mw,
        g.fossil_mw,
        g.nuclear_mw,
        g.other_generation_mw,
        g.solar_mw,
        g.wind_mw,
        g.hydro_mw,
        g.gas_mw,
        g.load_mw,
        g.net_cross_border_mw,

        -- Pivoted weather metrics from strategic country hubs
        w.demand_temp_c,
        w.solar_hub_radiation_wm2,
        w.solar_hub_cloud_cover_pct,
        w.wind_hub_speed_100m_ms,
        w.avg_country_temp_c
    FROM prices p
    LEFT JOIN generation g
      ON p.country  = g.country
     AND p.hour_utc = g.hour_utc
    LEFT JOIN weather w
      ON p.country  = w.country
     AND p.hour_utc = w.hour_utc
)

SELECT
    *,

    -- Energy mix shares (%) using NULLIF to prevent division by zero
    ROUND((renewable_mw / NULLIF(total_generation_mw, 0)) * 100, 2)
        AS renewable_share_pct,
    ROUND((fossil_mw / NULLIF(total_generation_mw, 0)) * 100, 2)
        AS fossil_share_pct,
    ROUND(((renewable_mw + nuclear_mw) / NULLIF(total_generation_mw, 0)) * 100, 2)
        AS clean_energy_share_pct,

    -- Window functions: 24-hour rolling average price and 24-hour price delta
    ROUND(
        AVG(avg_price_eur_mwh) OVER (
            PARTITION BY country
            ORDER BY hour_utc
            ROWS BETWEEN 23 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_24h_avg_price_eur_mwh,

    ROUND(
        avg_price_eur_mwh - LAG(avg_price_eur_mwh, 24) OVER (
            PARTITION BY country
            ORDER BY hour_utc
        ),
        2
    ) AS price_diff_vs_24h_ago_eur_mwh
FROM joined