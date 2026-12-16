import json # Γράφουμε (json.dump), διαβάζουμε (json.load) αρχεία JSON.
import time # Για να βάλουμε παύσεις (sleep) ανάμεσα στις κλήσεις API ώστε να μην μας κόψει το API για υπερβολικό αριθμό αιτημάτων
from pathlib import Path # Σύγχρονος τρόπος της Python για να φτιάχνουμε φακέλους και διαδρομές αρχείων χωρίς να μπλέκουμε με / και \ των Windows
import requests # Για να κάνουμε κλήσεις HTTP (GET, POST, PUT, DELETE) σε APIs
from datetime import datetime, timezone # Για να μετατρέπουμε timestamps σε datetime αντικείμενα και να τα κάνουμε timezone-aware (UTC)
from db import get_connection # O «μεταφραστής» Python ↔ PostgreSQL - Εισάγουμε τη λειτουργία get_connection από το αρχείο db.py για να συνδεθούμε με τη βάση PostgreSQL
from http_client import SESSION, DEFAULT_TIMEOUT

# Στάδιο 1: Εδώ χτυπάμε το API και αποθηκεύουμε αυτούσια την απάντηση στον δίσκο πριν κάνουμε οτιδήποτε άλλο
def fetch_and_save_raw(country, bzn, start_date, end_date):
    url = "https://api.energy-charts.info/price" # 1. Κλήση στο API με τις μεταβλητές country, start_date, end_date
    params = {
        "bzn": bzn,
        "start": start_date,
        "end": end_date,
    }
    response = SESSION.get(url, params=params, timeout=DEFAULT_TIMEOUT) # Τα κολλάει μόνη της στο URL και βάζει όριο αναμονής 20 δευτερόλεπτα για να μην «κολλήσει» επ' άπειρον το script αν πέσει το API
    response.raise_for_status() # Αν η απάντηση δεν είναι 200 OK, θα σηκώσει εξαίρεση και θα σταματήσει το script αντί να αποθηκεύσει ένα χαλασμένο JSON. Αν είναι 200 OK, συνεχίζει κανονικά.

    data = response.json() # 2. Μετατροπή της απάντησης σε Python dictionary

    # 3. Δημιουργία φακέλου και ονόματος αρχείου
    raw_dir = Path("data/raw/energy_charts/prices") # Φτιάχνει την διεύθυνση του φακέλου όπου θα αποθηκευτεί το JSON. Δεν τον φτιάχνει ακόμα, απλώς φτιάχνει ένα αντικείμενο Path (με έξυπνα εργαλεία πάνω του) που αντιπροσωπεύει τη διαδρομή.
    raw_dir.mkdir(parents=True, exist_ok=True) # Φτιάχνει τον φάκελο αν δεν υπάρχει ήδη, και αν υπάρχουν υποφάκελοι, τους φτιάχνει κι αυτούς (parents=True). Αν υπάρχει ήδη ο φάκελος, δεν κάνει τίποτα (exist_ok=True).
    file_path = raw_dir / f"{country}_{start_date}_{end_date}.json" # Φτιάχνει το όνομα του αρχείου με country, start_date και end_date

    # 4. Αποθήκευση του data μέσα στο file_path
    with open(file_path, "w", encoding="utf-8") as f: # Ανοίγει το αρχείο για εγγραφή ("w" = write) με κωδικοποίηση UTF-8. Αν δεν υπάρχει, το φτιάχνει. Αν υπάρχει, το σβήνει και γράφει από την αρχή.
        json.dump(data, f, indent=2) # Αποθηκεύει το data (Python dictionary) σε JSON αρχείο με όμορφη μορφοποίηση (indent=2)

    return file_path

# Στάδιο 2: Εδώ διαβάζουμε το JSON που κατεβάσαμε και το μετατρέπουμε σε λίστα από tuples για να το φορτώσουμε στη βάση
def parse_raw_prices(file_path, country):
    with open(file_path, "r", encoding="utf-8") as f: # 1. Άνοιγμα και διάβασμα του τοπικού JSON αρχείου ("r" = read)
        data = json.load(f) # Μετατροπή του JSON σε Python dictionary - Αρχείο JSON από τον δίσκο προς Python dictionary

    # 2. Παίρνουμε τις 2 λίστες από το dictionary data
    timestamps = data["unix_seconds"] # η 1η τιμή του timestamps
    prices = data["price"] # αντιστοιχεί την 1η τιμή του prices

    # 3. Φτιάχνουμε τη λίστα με τις γραμμές για τη βάση
    rows = [] # Αρχικοποιούμε μια κενή λίστα για να βάλουμε τα tuples που θα φτιάξουμε
    for unix_ts, price in zip(timestamps, prices): # Ζευγαρώνουμε τα timestamps με τις τιμές τους (τιμή ανά timestamp) και φτιάχνουμε ένα tuple για κάθε ζευγάρι
        dt_utc = datetime.fromtimestamp(unix_ts, tz=timezone.utc) # Μετατρέπει το unix timestamp σε datetime αντικείμενο με timezone UTC
        rows.append((country, dt_utc, price, "energy-charts")) # Φτιάχνει ένα tuple με τις 4 τιμές και το προσθέτει στη λίστα rows. Η 5η στήλη (ingested_at) δεν χρειάζεται να μπει εδώ γιατί γεμίζει αυτόματα από τη βάση με DEFAULT NOW()

    return rows

# Στάδιο 3 — UPSERT_SQL & load_to_bronze(rows) (Idempotent Load) - Εδώ παίρνουμε τη λίστα rows και τη φορτώνουμε με ασφάλεια στην PostgreSQL:
UPSERT_SQL = """
INSERT INTO bronze.energy_prices (country, timestamp_utc, price_eur_mwh, source) 
VALUES (%s, %s, %s, %s)  -- Τα 4 placeholders αντιστοιχούν ένα-προς-ένα στα 4 στοιχεία κάθε tuple. Το psycopg βάζει εκεί τις τιμές με ασφάλεια
ON CONFLICT (country, timestamp_utc) -- Αν υπάρχει ήδη γραμμή με το ίδιο country και timestamp_utc (ίδιο Primary Key), τότε κάνει UPDATE αντί για INSERT
DO UPDATE SET
    price_eur_mwh = EXCLUDED.price_eur_mwh, -- ενημερώνει την τιμή (price_eur_mwh)
    source = EXCLUDED.source, -- ενημερώνει την πηγή (source)
    ingested_at = NOW(); -- ενημερώνει την ώρα εισαγωγής (ingested_at) με την τρέχουσα ώρα
"""


def load_to_bronze(rows):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, rows) # Εκτελεί την εντολή UPSERT_SQL για κάθε tuple στη λίστα rows. Το psycopg βάζει τις τιμές με ασφάλεια στα %s placeholders
        conn.commit() # Κλειδώνει οριστικά τις 672 εγγραφές στη βάση


# (ενιαίος κωδικός χώρας στη βάση, bidding zone στο API)
ZONES = [
    ("GR", "GR"),
    ("DE", "DE-LU"),
    ("FR", "FR"),
]


def run(start_date: str, end_date: str):
    """Κατεβάζει, επεξεργάζεται και φορτώνει τιμές ρεύματος για όλες τις χώρες."""
    for country, bzn in ZONES:
        file_path = fetch_and_save_raw(country, bzn, start_date, end_date)
        rows = parse_raw_prices(file_path, country)
        load_to_bronze(rows)
        print(f"[PRICES | {country} ({bzn})] Φορτώθηκαν {len(rows)} γραμμές ({start_date} -> {end_date}).")
        time.sleep(1.5)  # Παύση για το rate limit του Energy-Charts


if __name__ == "__main__":
    run("2026-12-01", "2026-12-07")