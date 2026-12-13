# Η σύνδεση με τη βάση - Αυτό το αρχείο περιέχει τη λειτουργία για τη σύνδεση με τη βάση δεδομένων PostgreSQL χρησιμοποιώντας το psycopg και τις μεταβλητές περιβάλλοντος από το αρχείο .env.
import os
import psycopg # O «μεταφραστής» Python ↔ PostgreSQL - Εισάγουμε τη βιβλιοθήκη psycopg για να συνδεθούμε με τη βάση PostgreSQL
from dotenv import load_dotenv # Εισάγουμε τη βιβλιοθήκη dotenv για να φορτώσουμε τις μεταβλητές περιβάλλοντος από το αρχείο .env

# Φορτώνουμε τις μεταβλητές από το αρχείο .env
load_dotenv()

def get_connection():
    """Δημιουργεί και επιστρέφει μια σύνδεση με τη βάση PostgreSQL."""
    database_url = os.getenv("DATABASE_URL") # Παίρνουμε το DATABASE_URL από το .env

    if not database_url:
        raise ValueError("Δεν βρέθηκε το DATABASE_URL στο αρχείο .env!")

    return psycopg.connect(database_url) # Επιστρέφει ένα αντικείμενο σύνδεσης με τη βάση δεδομένων

# Αυτό το κομμάτι τρέχει μόνο αν εκτελέσουμε απευθείας αυτό το αρχείο (για δοκιμή)
if __name__ == "__main__":
    with get_connection() as conn: # Χρησιμοποιούμε το context manager για να διαχειριστούμε τη σύνδεση - φροντίζει να κλείνει αυτόματα τη σύνδεση μόλις τελειώσει η δουλειά
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            result = cur.fetchone()
            print("Επιτυχής σύνδεση στη βάση!")
            print("Έκδοση:", result[0])