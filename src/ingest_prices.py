import json
from pathlib import Path
import requests
from datetime import datetime, timezone
from db import get_connection

def fetch_and_save_raw(country, start_date, end_date):
    # 1. Κλήση στο API (ίδια με το preview_data.py, αλλά με τις μεταβλητές country, start_date, end_date)
    url = "https://api.energy-charts.info/price"
    params = {
        "bzn": country,
        "start": start_date,
        "end": end_date,
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    # 2. Μετατροπή της απάντησης σε Python dictionary
    data = response.json()

    # 3. Δημιουργία φακέλου και ονόματος αρχείου
    raw_dir = Path("data/raw/energy_charts/prices")
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_path = raw_dir / f"{country}_{start_date}_{end_date}.json"

    # 4. Αποθήκευση του data μέσα στο file_path
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return file_path


def parse_raw_prices(file_path, country):
    # 1. Άνοιγμα και διάβασμα του τοπικού JSON αρχείου ("r" = read)
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 2. Παίρνουμε τις 2 λίστες από το dictionary data
    timestamps = data["unix_seconds"]
    prices = data["price"]

    # 3. Φτιάχνουμε τη λίστα με τις γραμμές για τη βάση
    rows = []
    for unix_ts, price in zip(timestamps, prices):
        dt_utc = datetime.fromtimestamp(unix_ts, tz=timezone.utc)
        rows.append((country, dt_utc, price, "energy-charts"))

    return rows


UPSERT_SQL = """
INSERT INTO bronze.energy_prices (country, timestamp_utc, price_eur_mwh, source)
VALUES (%s, %s, %s, %s)
ON CONFLICT (country, timestamp_utc)
DO UPDATE SET
    price_eur_mwh = EXCLUDED.price_eur_mwh,
    source = EXCLUDED.source,
    ingested_at = NOW();
"""


def load_to_bronze(rows):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, rows)
        conn.commit()


if __name__ == "__main__":
    country = "GR"
    start_date = "2026-12-01"
    end_date = "2026-12-07"

    file_path = fetch_and_save_raw(country, start_date, end_date)
    rows = parse_raw_prices(file_path, country)
    load_to_bronze(rows)

    print(f"Ολοκληρώθηκε! Φορτώθηκαν {len(rows)} γραμμές στο bronze.energy_prices.")