# Η σύνδεση με τη βάση - Υποστηρίζει τοπικό Docker (dev) και Neon Cloud PostgreSQL (prod)
import os
import psycopg
from dotenv import load_dotenv

# Φορτώνει το .env αν υπάρχει τοπικά (στο GitHub Actions οι μεταβλητές έρχονται από Secrets)
load_dotenv()


def get_connection(target: str | None = None):
    """Δημιουργεί και επιστρέφει σύνδεση PostgreSQL για 'dev' (Docker) ή 'prod' (Neon)."""
    env_target = (target or os.getenv("DB_TARGET", "dev")).strip().lower()

    if env_target == "prod":
        required_vars = ["NEON_HOST", "NEON_DB", "NEON_USER", "NEON_PASSWORD"]
        missing = [var for var in required_vars if not os.getenv(var)]
        if missing:
            raise ValueError(f"Λείπουν οι μεταβλητές Neon: {', '.join(missing)}")

        return psycopg.connect(
            host=os.getenv("NEON_HOST"),
            port=int(os.getenv("NEON_PORT", "5432")),
            dbname=os.getenv("NEON_DB"),
            user=os.getenv("NEON_USER"),
            password=os.getenv("NEON_PASSWORD"),
            sslmode="require",
        )

    if env_target == "dev":
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise ValueError("Δεν βρέθηκε το DATABASE_URL στο αρχείο .env!")
        return psycopg.connect(database_url)

    raise ValueError(f"Άγνωστο DB_TARGET='{env_target}'. Επιτρεπτές τιμές: 'dev' ή 'prod'.")


# Τρέχει μόνο όταν εκτελούμε απευθείας το αρχείο για έλεγχο σύνδεσης
if __name__ == "__main__":
    active_target = os.getenv("DB_TARGET", "dev").strip().lower()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), version();")
            db_name, version = cur.fetchone()
            print(f"Επιτυχής σύνδεση! Target: {active_target} | DB: {db_name}")
            print("Έκδοση:", version)