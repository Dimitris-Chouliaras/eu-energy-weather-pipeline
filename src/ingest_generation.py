import json
from pathlib import Path
import requests
from datetime import datetime, timezone
import time
from db import get_connection
from http_client import SESSION, DEFAULT_TIMEOUT

# Στάδιο 1: Εδώ χτυπάμε το API και αποθηκεύουμε αυτούσια την απάντηση στον δίσκο πριν κάνουμε οτιδήποτε άλλο
def fetch_and_save_raw(country, start_date, end_date):
    # 1. Κλήση στο API με τις μεταβλητές country, start_date, end_date
    url = "https://api.energy-charts.info/public_power"
    params = {
        "country": country.lower(),
        "start": start_date,
        "end": end_date,
    }
    response = SESSION.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    response.raise_for_status()

    # 2. Μετατροπή της απάντησης σε Python dictionary
    data = response.json()

    # 3. Δημιουργία φακέλου και ονόματος αρχείου
    raw_dir = Path("data/raw/energy_charts/generation")
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_path = raw_dir / f"{country}_{start_date}_{end_date}.json"

    # 4. Αποθήκευση του data μέσα στο file_path
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return file_path


# Στάδιο 2: Εδώ διαβάζουμε το JSON που κατεβάσαμε και το μετατρέπουμε σε λίστα από tuples για να το φορτώσουμε στη βάση
def parse_raw_generation(file_path, country):
    # 1. Άνοιγμα και διάβασμα του τοπικού JSON αρχείου
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 2. Παίρνουμε τη λίστα με τα timestamps και τη λίστα με τις πηγές παραγωγής
    timestamps = data["unix_seconds"]
    production_types = data["production_types"]

    # 3. Διπλό loop: για κάθε πηγή, ζευγαρώνουμε timestamps με τις τιμές της (MW)
    rows = []
    for item in production_types:
        prod_name = item["name"]
        values = item["data"]

        for unix_ts, val in zip(timestamps, values):
            dt_utc = datetime.fromtimestamp(unix_ts, tz=timezone.utc)
            rows.append((country, dt_utc, prod_name, val, "energy-charts"))

    return rows


# Στάδιο 3 — UPSERT_SQL & load_to_bronze(rows) (Idempotent Load) - Εδώ παίρνουμε τη λίστα rows και τη φορτώνουμε με ασφάλεια στην PostgreSQL:
UPSERT_SQL = """
INSERT INTO bronze.energy_generation (country, timestamp_utc, production_type, value_mw, source)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (country, timestamp_utc, production_type)
DO UPDATE SET
    value_mw = EXCLUDED.value_mw,
    source = EXCLUDED.source,
    ingested_at = NOW();
"""

def load_to_bronze(rows):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, rows) # Εκτελεί την εντολή UPSERT_SQL για κάθε tuple στη λίστα rows. Το psycopg βάζει τις τιμές με ασφάλεια στα %s placeholders
        conn.commit() # Κλειδώνει οριστικά τις εγγραφές στη βάση


COUNTRIES = ["GR", "DE", "FR"]


def run(start_date: str, end_date: str):
    """Κατεβάζει, επεξεργάζεται και φορτώνει παραγωγή ενέργειας για όλες τις χώρες."""
    for country in COUNTRIES:
        file_path = fetch_and_save_raw(country, start_date, end_date)
        rows = parse_raw_generation(file_path, country)
        load_to_bronze(rows)
        print(f"[GENERATION | {country}] Φορτώθηκαν {len(rows)} γραμμές ({start_date} -> {end_date}).")
        time.sleep(1.5)  # Παύση για το rate limit του Energy-Charts


if __name__ == "__main__":
    run("2026-12-01", "2026-12-07")