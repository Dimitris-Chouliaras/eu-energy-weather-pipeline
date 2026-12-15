# ⚡ EU Energy & Weather Data Pipeline

[![Live Dashboard](https://img.shields.io/badge/Streamlit-Live%20Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://eu-energy-weather-pipeline-visuals.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![dbt](https://img.shields.io/badge/dbt-Core-FF694B?logo=dbt&logoColor=white)](https://www.getdbt.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon%20Cloud-4169E1?logo=postgresql&logoColor=white)](https://neon.tech/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Daily%20ETL-2088FF?logo=githubactions&logoColor=white)](https://github.com/features/actions)

🌐 **Language:** [English](#-english) | [Ελληνικά](#-ελληνικά)

---

## 🇬🇧 English

### Overview
An end-to-end **Data Engineering & Analytics** pipeline that ingests, transforms, tests, and visualizes hourly electricity prices, power generation mix, and weather conditions across three European energy markets (**Greece**, **Germany**, and **France**).

The pipeline runs automatically every day via **GitHub Actions**, stores data in **Neon Cloud PostgreSQL** following the **Medallion Architecture** (`bronze` → `silver` → `gold`), validates data quality with **dbt**, and serves a live multilingual dashboard on **Streamlit Community Cloud**.

🔗 **Live Dashboard:** [https://eu-energy-weather-pipeline-visuals.streamlit.app/](https://eu-energy-weather-pipeline-visuals.streamlit.app/)

---

### Architecture & Tech Stack

```text
Energy-Charts API (Prices & Generation) ──┐
                                          ├──► Python Ingestion (Idempotent UPSERT)
Open-Meteo Archive API (9 Weather Hubs) ──┘                 │
                                                            ▼
                                            Neon Cloud PostgreSQL (Bronze)
                                                            │
                                                            ▼
                                      dbt Core (Silver Views → Gold Star Schema + 21 Tests)
                                                            │
                                                            ▼
                                     Streamlit Community Cloud (Interactive Dashboard)
                                     ▲
                     GitHub Actions (Daily Cron @ 06:00 UTC)
```

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Ingestion** | Python (`requests`, `psycopg`) | Fetches raw JSONs, parses & performs idempotent `UPSERT` loads (`src/run_pipeline.py`) |
| **Storage** | PostgreSQL (Docker `dev` / Neon `prod`) | Cloud data warehouse structured into `bronze`, `silver`, and `gold` schemas |
| **Transformation** | dbt Core (`energy_dbt/`) | 9 SQL models, 1 seed, 21 data quality tests (unique, not_null, accepted_values, relationships) |
| **Automation** | GitHub Actions | Scheduled daily pipeline at `06:00 UTC` + manual `workflow_dispatch` backfill |
| **Visualization** | Streamlit & Plotly | Live multilingual (`EN / EL / DE / FR`) dashboard with Daily/Hourly resolution & map |

---

### Data Lineage (dbt DAG)

![dbt Lineage Graph](assets/lineage_graph.png)

* **Bronze:** Raw 15-min/hourly API records (`energy_prices`, `energy_generation`, `weather_hourly`).
* **Silver:** Cleaned staging views (`stg_*`) and hourly aggregations/pivots (`int_*`).
* **Gold (Star Schema):**
  * `fct_energy_weather_hourly`: Hourly prices, generation mix, renewable/clean shares, 24h rolling averages, and pivoted weather hubs per country.
  * `fct_weather_by_city`: Hourly weather metrics per city linked to `dim_locations`.
  * `dim_locations`: 9 strategic European weather hubs (Demand, Solar, and Wind hubs for GR, DE, FR).

---

### Project Structure

```text
eu-energy-weather-pipeline/
├── .github/workflows/
│   └── daily_pipeline.yml      # Automated daily ingestion + dbt build
├── assets/
│   └── lineage_graph.png       # dbt DAG screenshot
├── energy_dbt/                 # dbt project (models, seeds, tests, profiles.yml)
├── src/
│   ├── db.py                   # Target-switching DB connection (dev/prod)
│   ├── init_db.py              # Bronze schema & table initialization
│   ├── ingest_prices.py        # Energy-Charts prices ingestion
│   ├── ingest_generation.py    # Energy-Charts power generation ingestion
│   ├── ingest_weather.py       # Open-Meteo archive weather ingestion
│   ├── run_pipeline.py         # Main CLI orchestrator (--days / --start-date)
│   └── translations.py         # Multilingual UI dictionary (EN/EL/DE/FR)
├── app.py                      # Streamlit analytics dashboard
├── docker-compose.yml          # Local PostgreSQL instance for dev
└── requirements.txt            # Python dependencies
```

---

### How to Run Locally

#### 1. Clone the repository & create a virtual environment
```bash
git clone [https://github.com/Dimitris-Chouliaras/eu-energy-weather-pipeline.git](https://github.com/Dimitris-Chouliaras/eu-energy-weather-pipeline.git)
cd eu-energy-weather-pipeline

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

#### 2. Configure environment variables
Create a `.env` file in the project root:
```env
# Local PostgreSQL (Docker - dev)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=energy_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Neon Cloud PostgreSQL (prod)
NEON_HOST=your-neon-host.aws.neon.tech
NEON_PORT=5432
NEON_DB=neondb
NEON_USER=neondb_owner
NEON_PASSWORD=your_neon_password
```

#### 3. Start local database (optional, for `dev` target)
```bash
docker compose up -d
```

#### 4. Run the Ingestion Pipeline & dbt Build
```bash
# Ingest last 7 days into dev (default) or set DB_TARGET=prod for Neon
python src/run_pipeline.py --days 7

# Run dbt models, seed & data tests
cd energy_dbt
dbt deps
dbt build --target dev
cd ..
```

#### 5. Launch the Streamlit Dashboard
```bash
streamlit run app.py
```

---

## 🇬🇷 Ελληνικά

### Επισκόπηση
Ένα ολοκληρωμένο **end-to-end Data Engineering & Analytics** pipeline που συλλέγει, μετασχηματίζει, ελέγχει και οπτικοποιεί ωριαίες τιμές ηλεκτρικής ενέργειας, το ενεργειακό μείγμα παραγωγής και μετεωρολογικά δεδομένα για τρεις ευρωπαϊκές αγορές (**Ελλάδα**, **Γερμανία**, **Γαλλία**).

Το pipeline εκτελείται αυτόματα κάθε μέρα μέσω **GitHub Actions**, αποθηκεύει τα δεδομένα σε **Neon Cloud PostgreSQL** με **Medallion Architecture** (`bronze` → `silver` → `gold`), επαληθεύει την ποιότητα δεδομένων με **dbt** και τροφοδοτεί ένα ζωντανό, πολύγλωσσο dashboard στο **Streamlit Community Cloud**.

🔗 **Ζωντανό Dashboard:** [https://eu-energy-weather-pipeline-visuals.streamlit.app/](https://eu-energy-weather-pipeline-visuals.streamlit.app/)

---

### Αρχιτεκτονική & Τεχνολογίες

* **Πηγές Δεδομένων:**
  * **Energy-Charts API:** Τιμές ηλεκτρικής ενέργειας (EUR/MWh) και παραγωγή ανά πηγή (Solar, Wind, Hydro, Nuclear, Gas κ.ά.) για `GR`, `DE`, `FR`.
  * **Open-Meteo Archive API:** Ωριαίος καιρός (θερμοκρασία, άνεμος στα 100m, ηλιακή ακτινοβολία, νεφοκάλυψη) για 9 στρατηγικά σημεία (Αθήνα, Κοζάνη, Κάρυστος, Φρανκφούρτη, Αμβούργο, Μόναχο, Παρίσι, Λυών, Μασσαλία).
* **Ingestion (Python):** Idempotent `UPSERT` (`ON CONFLICT ... DO UPDATE`) μέσω `src/run_pipeline.py` με υποστήριξη για backfill (`--days N`) και αυτόματο κυλιόμενο παράθυρο 5 ημερών lag (λόγω καθυστέρησης δημοσίευσης του Open-Meteo ERA5).
* **Data Warehouse (PostgreSQL / Neon):** Υποστήριξη τοπικής βάσης (`dev` σε Docker) και cloud βάσης (`prod` σε Neon) με schemas `bronze`, `silver`, `gold`.
* **Μετασχηματισμοί & Tests (dbt Core):** 9 μοντέλα SQL, 1 seed και 21 αυτοματοποιημένα data quality tests (`unique`, `not_null`, `accepted_values`, `relationships`).
* **Αυτοματοποίηση (GitHub Actions):** Καθημερινή εκτέλεση στις `06:00 UTC` + δυνατότητα χειροκίνητου backfill (`workflow_dispatch`).
* **Οπτικοποίηση (Streamlit & Plotly):** Διαδραστικό dashboard σε 4 γλώσσες (`EN / EL / DE / FR`), επιλογή Ημερήσιας/Ωριαίας ανάλυσης, αυτόματα insights και χάρτης των 9 Weather Hubs.

---

### Οδηγίες Τοπικής Εκτέλεσης

#### 1. Λήψη κώδικα & δημιουργία εικονικού περιβάλλοντος
```bash
git clone [https://github.com/Dimitris-Chouliaras/eu-energy-weather-pipeline.git](https://github.com/Dimitris-Chouliaras/eu-energy-weather-pipeline.git)
cd eu-energy-weather-pipeline

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

#### 2. Ρύθμιση μεταβλητών περιβάλλοντος (`.env`)
Δημιούργησε ένα αρχείο `.env` στη ρίζα του project με τα στοιχεία της τοπικής (`dev`) ή/και της Neon Cloud (`prod`) βάσης σου (όπως φαίνεται στο αγγλικό παράδειγμα παραπάνω).

#### 3. Εκτέλεση Pipeline & dbt
```bash
# Εκκίνηση τοπικής PostgreSQL (προαιρετικά, για dev)
docker compose up -d

# Φόρτωση δεδομένων στο Bronze (π.χ. τελευταίες 7 μέρες)
python src/run_pipeline.py --days 7

# Εκτέλεση dbt μοντέλων και tests
cd energy_dbt
dbt deps
dbt build --target dev
cd ..
```

#### 4. Εκκίνηση του Streamlit Dashboard
```bash
streamlit run app.py
```

---

### Author
**Dimitrios Chouliaras** — [GitHub](https://github.com/Dimitris-Chouliaras) | [LinkedIn](https://www.linkedin.com/in/dimitrios-chouliaras)