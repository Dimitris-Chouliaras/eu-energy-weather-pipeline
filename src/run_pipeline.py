"""
Κεντρικό script εκτέλεσης του Bronze ingestion pipeline.

Παραδείγματα εκτέλεσης:
  - Καθημερινό run (default: 3 μέρες παράθυρο με 5 μέρες ERA5 lag):
      python src/run_pipeline.py
  - Αρχικό backfill 30 ημερών:
      python src/run_pipeline.py --days 30
  - Συγκεκριμένο εύρος ημερομηνιών:
      python src/run_pipeline.py --start-date 2026-11-15 --end-date 2026-12-10
"""
import argparse
import os
from datetime import date, datetime, timedelta, timezone

import ingest_generation
import ingest_prices
import ingest_weather
from init_db import init_db

# Το Open-Meteo ERA5 archive έχει 5 μέρες καθυστέρηση δημοσίευσης
DEFAULT_LAG_DAYS = 5
# 3 μέρες κυλιόμενο παράθυρο UPSERT καλύπτει τυχόν καθυστερημένες αναθεωρήσεις
DEFAULT_WINDOW_DAYS = 3


def resolve_dates(start_arg: str | None, end_arg: str | None, days: int) -> tuple[str, str]:
    """Υπολογίζει το (start_date, end_date) είτε από ορίσματα είτε δυναμικά με βάση το σήμερα (UTC)."""
    if start_arg and end_arg:
        return start_arg, end_arg
    if start_arg or end_arg:
        raise ValueError("Πρέπει να δώσεις και τα δύο --start-date και --end-date μαζί.")

    today_utc = datetime.now(timezone.utc).date()
    end_dt = today_utc - timedelta(days=DEFAULT_LAG_DAYS)
    start_dt = end_dt - timedelta(days=days - 1)
    return start_dt.isoformat(), end_dt.isoformat()


def main():
    parser = argparse.ArgumentParser(description="Run EU Energy & Weather Bronze Ingestion Pipeline")
    parser.add_argument("--days", type=int, default=DEFAULT_WINDOW_DAYS, help="Πλήθος ημερών προς τα πίσω (default: 3)")
    parser.add_argument("--start-date", type=str, default=None, help="Αρχική ημερομηνία YYYY-MM-DD")
    parser.add_argument("--end-date", type=str, default=None, help="Τελική ημερομηνία YYYY-MM-DD")
    args = parser.parse_args()

    start_date, end_date = resolve_dates(args.start_date, args.end_date, args.days)
    # 1 μέρα buffer νωρίτερα στον καιρό ώστε να καλύπτεται η διαφορά CET/EET vs UTC της 1ης μέρας
    weather_start_date = (date.fromisoformat(start_date) - timedelta(days=1)).isoformat()

    active_target = os.getenv("DB_TARGET", "dev").strip().lower()
    print("=" * 60)
    print(f"Εκκίνηση Ingestion Pipeline | Target: {active_target}")
    print(f"Ενέργεια (Prices & Generation): {start_date} -> {end_date}")
    print(f"Καιρός (Open-Meteo με 1d buffer): {weather_start_date} -> {end_date}")
    print("=" * 60)

    # 1. Διασφαλίζει ότι υπάρχει το bronze schema και οι 3 πίνακες
    init_db()

    # 2. Τρέχει τα 3 ingestion βήματα με τη σειρά
    ingest_prices.run(start_date, end_date)
    ingest_generation.run(start_date, end_date)
    ingest_weather.run(weather_start_date, end_date)

    print("=" * 60)
    print("Το Bronze ingestion ολοκληρώθηκε επιτυχώς!")
    print("=" * 60)


if __name__ == "__main__":
    main()