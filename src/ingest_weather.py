import json
from pathlib import Path
import requests
from datetime import datetime, timezone
from db import get_connection

def fetch_and_save_raw(country, latitude, longitude, start_date, end_date):
    # 1. Κλήση στο API με τις μεταβλητές country, start_date, end_date
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m,wind_speed_100m,shortwave_radiation,cloud_cover",
        "timezone": "GMT",
        "wind_speed_unit": "ms",
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    # 2. Μετατροπή της απάντησης σε Python dictionary
    data = response.json()

    # 3. Δημιουργία φακέλου και ονόματος αρχείου
    raw_dir = Path("data/raw/open_meteo/weather")
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_path = raw_dir / f"{country}_{start_date}_{end_date}.json"

    # 4. Αποθήκευση του data μέσα στο file_path
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return file_path


# Στάδιο 2: Εδώ διαβάζουμε το JSON που κατεβάσαμε και το μετατρέπουμε σε λίστα από tuples για να το φορτώσουμε στη βάση
def parse_raw_weather(file_path, country):
    # 1. Άνοιγμα και διάβασμα του τοπικού JSON αρχείου
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 2. Μπαίνουμε στο "hourly" και τραβάμε τις 4 παράλληλες λίστες
    hourly = data["hourly"] # Μπαίνουμε ένα επίπεδο πιο μέσα (hourly = data["hourly"])
    timestamps = hourly["time"]
    temps = hourly["temperature_2m"]
    winds = hourly["wind_speed_100m"]
    radiations = hourly["shortwave_radiation"]
    clouds = hourly["cloud_cover"]

    # 3. Ζευγαρώνουμε και τις 4 λίστες μαζί με zip()
    rows = []
    for ts, temp, wind, rad, cloud in zip(timestamps, temps, winds, radiations, clouds):
        dt_utc = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)
        rows.append((country, dt_utc, temp, wind, rad, cloud, "open-meteo"))

    return rows


# Στάδιο 3 — UPSERT_SQL & load_to_bronze(rows) (Idempotent Load) - Εδώ παίρνουμε τη λίστα rows και τη φορτώνουμε με ασφάλεια στην PostgreSQL:
UPSERT_SQL = """
INSERT INTO bronze.weather_hourly (country, timestamp_utc, temperature_2m, wind_speed_100m, shortwave_radiation, cloud_cover, source)
VALUES (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (country, timestamp_utc)
DO UPDATE SET
    temperature_2m = EXCLUDED.temperature_2m,
    wind_speed_100m = EXCLUDED.wind_speed_100m,
    shortwave_radiation = EXCLUDED.shortwave_radiation,
    cloud_cover = EXCLUDED.cloud_cover,
    source = EXCLUDED.source,
    ingested_at = NOW();
"""

def load_to_bronze(rows):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, rows) # Εκτελεί την εντολή UPSERT_SQL για κάθε tuple στη λίστα rows. Το psycopg βάζει τις τιμές με ασφάλεια στα %s placeholders
        conn.commit() # Κλειδώνει οριστικά τις εγγραφές στη βάση

if __name__ == "__main__": # Προσωρινές τιμές για δοκιμή του script
    country = "GR"
    latitude = 37.9838
    longitude = 23.7275
    start_date = "2026-12-01"
    end_date = "2026-12-07"

    file_path = fetch_and_save_raw(country, latitude, longitude, start_date, end_date)
    rows = parse_raw_weather(file_path, country)
    load_to_bronze(rows)

    print(f"Ολοκληρώθηκε! Φορτώθηκαν {len(rows)} γραμμές στο bronze.weather_hourly.")