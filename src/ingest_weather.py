import json
from pathlib import Path
import requests
from datetime import datetime, timezone
from db import get_connection
import time
from http_client import SESSION, DEFAULT_TIMEOUT

def fetch_and_save_raw(country, location, latitude, longitude, start_date, end_date):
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
    response = SESSION.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    response.raise_for_status()

    # 2. Μετατροπή της απάντησης σε Python dictionary
    data = response.json()

    # 3. Δημιουργία φακέλου και ονόματος αρχείου
    raw_dir = Path("data/raw/open_meteo/weather")
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_path = raw_dir / f"{country}_{location}_{start_date}_{end_date}.json"

    # 4. Αποθήκευση του data μέσα στο file_path
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return file_path


# Στάδιο 2: Εδώ διαβάζουμε το JSON που κατεβάσαμε και το μετατρέπουμε σε λίστα από tuples για να το φορτώσουμε στη βάση
def parse_raw_weather(file_path, country, location):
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
        rows.append((country, location, dt_utc, temp, wind, rad, cloud, "open-meteo"))

    return rows


# Στάδιο 3 — UPSERT_SQL & load_to_bronze(rows) (Idempotent Load) - Εδώ παίρνουμε τη λίστα rows και τη φορτώνουμε με ασφάλεια στην PostgreSQL:
UPSERT_SQL = """
INSERT INTO bronze.weather_hourly (country, location, timestamp_utc, temperature_2m, wind_speed_100m, shortwave_radiation, cloud_cover, source)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (country, location, timestamp_utc)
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


# (χώρα, σημείο, latitude, longitude)
LOCATIONS = [
    # Ελλάδα: ζήτηση (Αθήνα), ήλιος (Κοζάνη), άνεμος (Κάρυστος)
    ("GR", "Athens", 37.9838, 23.7275),
    ("GR", "Kozani", 40.3006, 21.7889),
    ("GR", "Karystos", 38.0156, 24.4203),
    # Γερμανία: ζήτηση (Φρανκφούρτη), άνεμος Βορρά (Αμβούργο), ήλιος Νότου (Μόναχο)
    ("DE", "Frankfurt", 50.1109, 8.6821),
    ("DE", "Hamburg", 53.5511, 9.9937),
    ("DE", "Munich", 48.1351, 11.5820),
    # Γαλλία: ζήτηση/θέρμανση (Παρίσι), κέντρο (Λυών), ήλιος & άνεμος Νότου (Μασσαλία)
    ("FR", "Paris", 48.8566, 2.3522),
    ("FR", "Lyon", 45.7640, 4.8357),
    ("FR", "Marseille", 43.2965, 5.3698),
]


def run(start_date: str, end_date: str):
    """Κατεβάζει, επεξεργάζεται και φορτώνει ωριαίο καιρό για και τις 9 πόλεις."""
    for country, location, lat, lon in LOCATIONS:
        file_path = fetch_and_save_raw(country, location, lat, lon, start_date, end_date)
        rows = parse_raw_weather(file_path, country, location)
        load_to_bronze(rows)
        print(f"[WEATHER | {country} - {location}] Φορτώθηκαν {len(rows)} γραμμές ({start_date} -> {end_date}).")
        time.sleep(1.0)


if __name__ == "__main__":
    run("2026-12-01", "2026-12-07")