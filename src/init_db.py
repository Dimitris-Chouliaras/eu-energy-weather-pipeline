from db import get_connection

# SQL εντολές για τη δημιουργία του bronze schema και των 3 πινάκων
INIT_SQL = """
-- Δημιουργία του σχήματος (φακέλου) για τα ακατέργαστα δεδομένα
CREATE SCHEMA IF NOT EXISTS bronze;

-- Δημιουργία του πίνακα για τις τιμές ηλεκτρικής ενέργειας
CREATE TABLE IF NOT EXISTS bronze.energy_prices (
    country TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    price_eur_mwh DOUBLE PRECISION,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, timestamp_utc)
);

-- Δημιουργία του πίνακα για την παραγωγή ενέργειας
CREATE TABLE IF NOT EXISTS bronze.energy_generation (
    country TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    production_type TEXT NOT NULL,
    value_mw DOUBLE PRECISION,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, timestamp_utc, production_type)
);

-- Δημιουργία του πίνακα για τις ωριαίες καιρικές προβλέψεις
CREATE TABLE IF NOT EXISTS bronze.weather_hourly (
    country TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    temperature_2m DOUBLE PRECISION,
    wind_speed_100m DOUBLE PRECISION,
    shortwave_radiation DOUBLE PRECISION,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, timestamp_utc)
);
"""

def init_db():
    """Δημιουργεί το bronze schema και τους πίνακες αν δεν υπάρχουν ήδη."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(INIT_SQL)
        conn.commit()
    print("Το schema 'bronze' και οι 3 πίνακες δημιουργήθηκαν επιτυχώς!")


if __name__ == "__main__":
    init_db()