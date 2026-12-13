# Η δημιουργία του schema και των 3 πινάκων - Η σύνδεση με τη βάση - Αυτό το αρχείο περιέχει τη λειτουργία για τη σύνδεση με τη βάση δεδομένων PostgreSQL χρησιμοποιώντας το psycopg και τις μεταβλητές περιβάλλοντος από το αρχείο .env.
from db import get_connection # O «μεταφραστής» Python ↔ PostgreSQL - Εισάγουμε τη λειτουργία get_connection από το αρχείο db.py για να συνδεθούμε με τη βάση PostgreSQL

# SQL εντολές για τη δημιουργία του bronze schema και των 3 πινάκων
INIT_SQL = """
-- Δημιουργία του σχήματος (φακέλου) για τα ακατέργαστα δεδομένα
CREATE SCHEMA IF NOT EXISTS bronze;

-- Δημιουργία του πίνακα για τις τιμές ηλεκτρικής ενέργειας
CREATE TABLE IF NOT EXISTS bronze.energy_prices (
    country TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    price_eur_mwh DOUBLE PRECISION,
    source TEXT NOT NULL,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, timestamp_utc)
);

-- Δημιουργία του πίνακα για την παραγωγή ενέργειας
CREATE TABLE IF NOT EXISTS bronze.energy_generation (
    country TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    production_type TEXT NOT NULL,
    value_mw DOUBLE PRECISION,
    source TEXT NOT NULL,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, timestamp_utc, production_type)
);

-- Δημιουργία του πίνακα για τις ωριαίες καιρικές προβλέψεις
CREATE TABLE IF NOT EXISTS bronze.weather_hourly (
    country TEXT NOT NULL,
    location TEXT NOT NULL,
    timestamp_utc TIMESTAMPTZ NOT NULL,
    temperature_2m DOUBLE PRECISION,
    wind_speed_100m DOUBLE PRECISION,
    shortwave_radiation DOUBLE PRECISION,
    cloud_cover DOUBLE PRECISION,
    source TEXT NOT NULL,
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (country, location, timestamp_utc)
);
"""

# Αυτή η συνάρτηση δημιουργεί το bronze schema και τους πίνακες αν δεν υπάρχουν ήδη.
def init_db(): 
    """Δημιουργεί το bronze schema και τους πίνακες αν δεν υπάρχουν ήδη."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(INIT_SQL)
        conn.commit()
    print("Το schema 'bronze' και οι 3 πίνακες δημιουργήθηκαν επιτυχώς!")


if __name__ == "__main__":
    init_db()

# docker exec -it energy_weather_postgres psql -U energy_user -d energy_weather -c "\dt bronze.*"
# Μορφη των πινάκων: \d bronze.energy_prices, \d bronze.energy_generation, \d bronze.weather_hourly
# === 1. ΤΙΜΕΣ ΡΕΥΜΑΤΟΣ (GR - 15λεπτα) ===
"""Ώρα (UTC)          |  Τιμή (EUR/MWh)
------------------------------------
2026-12-01 10:00   |          196.12
2026-12-01 10:15   |          196.12
2026-12-01 10:30   |          196.12
2026-12-01 10:45   |          198.12
2026-12-01 11:00   |          198.12

=== 2. ΠΑΡΑΓΩΓΗ ΕΝΕΡΓΕΙΑΣ (GR - ωριαία, σε MW) ===
Ώρα (UTC)          |    Ήλιος |   Άνεμος |  Φ.Αέριο | Λιγνίτης
--------------------------------------------------------------
2026-12-01 08:00   |   3834.0 |   2639.0 |   1734.0 |    322.0
2026-12-01 09:00   |   4936.0 |   2665.0 |   1209.0 |    315.0
2026-12-01 10:00   |   5392.0 |   2638.0 |   1342.0 |    315.0
2026-12-01 11:00   |   5254.0 |   2638.0 |   1133.0 |    339.0
2026-12-01 12:00   |   4620.0 |   2704.0 |   1545.0 |    322.0

Όλες οι διαθέσιμες στήλες παραγωγής/κατανάλωσης:
  - Hydro pumped storage consumption: -346.0 MW (στις 2026-12-01 10:00)
  - Battery Consumption: -618.0 MW (στις 2026-12-01 10:00)
  - Cross border electricity trading: -1571.5 MW (στις 2026-12-01 10:00)
  - Fossil brown coal / lignite: 315.0 MW (στις 2026-12-01 10:00)
  - Fossil gas: 1342.0 MW (στις 2026-12-01 10:00)
  - Hydro water reservoir: 133.0 MW (στις 2026-12-01 10:00)
  - Hydro pumped storage: 0.0 MW (στις 2026-12-01 10:00)
  - Battery: 0.0 MW (στις 2026-12-01 10:00)
  - Wind onshore: 2638.0 MW (στις 2026-12-01 10:00)
  - Solar: 5392.0 MW (στις 2026-12-01 10:00)
  - Load: 7605.0 MW (στις 2026-12-01 10:00)
  - Residual load: -425.0 MW (στις 2026-12-01 10:00)
  - Renewable share of load: 107.3 MW (στις 2026-12-01 10:00)
  - Renewable share of generation: 83.1 MW (στις 2026-12-01 10:00)

=== 3. ΚΑΙΡΟΣ ΑΘΗΝΑΣ (Open-Meteo - ωριαία) ===
Ώρα (UTC)          |  Θερμ.(°C) |  Άνεμος(km/h) |  Ήλιος(W/m²)
--------------------------------------------------------------
2026-12-01 10:00   |        7.6 |          24.0 |        273.0
2026-12-01 11:00   |        8.1 |          20.9 |        417.0
2026-12-01 12:00   |        8.0 |          23.1 |        357.0
2026-12-01 13:00   |        7.4 |          19.8 |        234.0
2026-12-01 14:00   |        6.9 |          13.1 |        139.0"""