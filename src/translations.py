"""Multilingual UI dictionary (EN / EL / DE / FR) for the Streamlit dashboard."""

TEXT = {
    "EN": {
        "title": "⚡ EU Energy & Weather Analytics",
        "caption": "Energy-Charts & Open-Meteo | Neon Cloud PostgreSQL + dbt Gold Layer | GR • DE • FR",
        "no_data": "No data found in gold.fct_energy_weather_hourly.",
        "filters": "Filters",
        "countries": "Countries",
        "date_range": "Date range (UTC)",
        "resolution": "Time Resolution",
        "res_options": ["Daily Avg", "Hourly"],
        "day_type": "Day type",
        "day_options": ["All", "Weekdays", "Weekends"],
        "select_country_warn": "Select at least one country from the sidebar.",
        "no_filtered_data": "No records match the selected filters.",
        "kpi_avg_price": "Avg Price",
        "kpi_neg_hours": "Negative Price Hours",
        "kpi_ren_share": "Avg Renewable Share",
        "kpi_clean_share": "Clean Energy (Ren+Nuc)",
        "kpi_avg_temp": "Avg Demand Hub Temp",
        "insight": "💡 **Key Insight:** Cheapest market: **{cheap_c}** ({cheap_v:.1f} €/MWh)  |  Highest Renewable Share: **{ren_c}** ({ren_v:.1f}%)  |  Peak price hour: **{peak_h:02d}:00 UTC**",
        "tabs": ["📈 Prices", "⚡ Energy Mix", "🌤️ Weather & Impact", "🗺️ Weather Hubs"],
        "view_select": "Select view:",
        "price_views": ["Price Trend", "Hourly Profile (00–23h)", "Distribution (Boxplot)"],
        "mix_views": ["Renewable Share (%)", "Mix Comparison (100%)", "Generation by Source", "Cross-Border Trade"],
        "weather_views": ["💨 Wind vs Generation", "☀️ Solar vs Generation", "💶 Renewables vs Price"],
        "mix_country_select": "Select country:",
        "map_title": "Strategic European Weather Monitoring Hubs (9 Cities)",
        "exp_map_table": "📋 Show Summary Table per Weather Hub",
        "exp_raw": "🔍 Preview Raw Rows (Gold Table)",
        "lbl_time": "Date / Time (UTC)",
        "lbl_hour_day": "Hour of Day (UTC)",
        "lbl_price": "Price (EUR/MWh)",
        "lbl_avg_price": "Avg Price (EUR/MWh)",
        "lbl_country": "Country",
        "lbl_ren_pct": "Renewable Share (%)",
        "lbl_mw": "Generation (MW)",
        "lbl_source": "Source",
        "lbl_share_pct": "Share (%)",
        "lbl_trade_mw": "Net Cross-Border (MW) [+Export / -Import]",
        "lbl_wind_ms": "Wind 100m (m/s)",
        "lbl_wind_mw": "Wind Generation (MW)",
        "lbl_rad": "Solar Radiation (W/m²)",
        "lbl_solar_mw": "Solar Generation (MW)",
        "lbl_role": "Hub Role",
        "lbl_temp": "Avg Temp (°C)",
        "data_status": "🕒 **Data Coverage:** `{start}` → `{end}` (UTC) · Updated daily via GitHub Actions *(5-day Open-Meteo archive lag)*",
        "utc_hint": "🕒 All timestamps are in **UTC** (Winter: GR = UTC+2, DE/FR = UTC+1 | Summer: GR = UTC+3, DE/FR = UTC+2).",
        "help_avg_price": "Simple average of hourly day-ahead wholesale electricity prices (€/MWh) across the selected countries and period.",
        "help_neg_hours": "Total count of country-hours with prices below 0 €/MWh (occurs during renewable oversupply when the grid pays to absorb excess power).",
        "help_ren_share": "Average hourly share of Renewables (Solar, Wind, Hydro) in total electricity generation.",
        "help_clean_share": "Average hourly share of low-carbon generation (Renewables + Nuclear). Highlights France's nuclear-heavy grid.",
        "help_avg_temp": "Average hourly temperature at the major urban demand hubs only (Athens for GR, Frankfurt for DE, Paris for FR).",
        "guide_title": "ℹ️ How to read this Dashboard (KPIs, Tabs & UTC Guide)",
        "guide_body": """
This dashboard explores **how weather and the electricity generation mix (solar, wind, nuclear, gas) drive wholesale electricity prices** across Greece (GR), Germany (DE), and France (FR).

**📊 The 5 KPIs**
* **Avg Price (€/MWh):** Wholesale market average for your selected filters. When multiple countries are selected, the breakdown below shows each country's individual average.
* **Negative Price Hours:** Total country-hours where prices dropped below 0 € due to surplus wind/solar generation.
* **Renewable vs Clean Energy Share:** Renewables cover Solar, Wind, and Hydro. *Clean Energy* adds **Nuclear**, showing why France maintains very low emissions even on calm, cloudy days.
* **Avg Temperature:** Measured strictly at the urban **demand hubs** (Athens, Frankfurt, Paris), where heating/cooling demand is concentrated.

**🗂️ The 4 Tabs**
1. **Prices:** Compare price trends over time, inspect the typical 24-hour curve (midday solar dip vs. evening peak), and check volatility via boxplots.
2. **Energy Mix:** Track daily renewable swings, compare each country's 100% generation identity, inspect how fossil gas fills solar/wind gaps, and check cross-border imports/exports (`0` line separates net importers vs. exporters).
3. **Weather & Impact:** Each dot is 1 hour. Verify how 100m wind speed drives wind MW, how radiation drives solar MW, and observe the **Merit Order Effect** (higher renewable share → lower electricity prices).
4. **Weather Hubs Map:** Shows the 9 targeted monitoring points (3 per country: *Demand*, *Solar*, and *Wind* hubs) and their average weather conditions.

**🕒 Timezone (UTC)**
All data is aligned in **UTC** to avoid daylight-saving gaps across countries:
* **Greece (GR):** `UTC + 2` (winter) / `UTC + 3` (summer) — e.g., `16:00 UTC` = `18:00` local in December.
* **Germany (DE) & France (FR):** `UTC + 1` (winter) / `UTC + 2` (summer) — e.g., `16:00 UTC` = `17:00` local in December.
""",
    },
    "EL": {
        "title": "⚡ Ανάλυση Ενέργειας & Καιρού ΕΕ",
        "caption": "Energy-Charts & Open-Meteo | Neon Cloud PostgreSQL + dbt Gold Layer | GR • DE • FR",
        "no_data": "Δεν βρέθηκαν δεδομένα στον πίνακα gold.fct_energy_weather_hourly.",
        "filters": "Φίλτρα",
        "countries": "Χώρες",
        "date_range": "Εύρος ημερομηνιών (UTC)",
        "resolution": "Ανάλυση Χρόνου",
        "res_options": ["Ημερήσιος Μέσος", "Ωριαία"],
        "day_type": "Τύπος ημέρας",
        "day_options": ["Όλες", "Καθημερινές", "Σαββατοκύριακα"],
        "select_country_warn": "Διάλεξε τουλάχιστον μία χώρα από το μενού αριστερά.",
        "no_filtered_data": "Δεν υπάρχουν εγγραφές για τον συνδυασμό φίλτρων που διάλεξες.",
        "kpi_avg_price": "Μέση Τιμή",
        "kpi_neg_hours": "Ώρες Αρνητικής Τιμής",
        "kpi_ren_share": "Μέσο Μερίδιο ΑΠΕ",
        "kpi_clean_share": "Καθαρή Ενέργεια (ΑΠΕ+Πυρ.)",
        "kpi_avg_temp": "Μέση Θερμ. Ζήτησης",
        "insight": "💡 **Συμπέρασμα:** Φθηνότερη αγορά: **{cheap_c}** ({cheap_v:.1f} €/MWh)  |  Υψηλότερο % ΑΠΕ: **{ren_c}** ({ren_v:.1f}%)  |  Ακριβότερη ώρα: **{peak_h:02d}:00 UTC**",
        "tabs": ["📈 Τιμές", "⚡ Ενεργειακό Μείγμα", "🌤️ Καιρός & Επίδραση", "🗺️ Χάρτης Hubs"],
        "view_select": "Επιλογή γραφήματος:",
        "price_views": ["Τάση Τιμών", "Ωριαίο Προφίλ (00–23h)", "Κατανομή (Boxplot)"],
        "mix_views": ["Μερίδιο ΑΠΕ (%)", "Σύγκριση Μείγματος (100%)", "Παραγωγή ανά Πηγή", "Διασυνοριακό Εμπόριο"],
        "weather_views": ["💨 Άνεμος vs Παραγωγή", "☀️ Ήλιος vs Παραγωγή", "💶 ΑΠΕ vs Τιμή"],
        "mix_country_select": "Επιλογή χώρας:",
        "map_title": "Στρατηγικά Σημεία Παρακολούθησης Καιρού (9 Πόλεις)",
        "exp_map_table": "📋 Προβολή Συγκεντρωτικού Πίνακα ανά Πόλη",
        "exp_raw": "🔍 Προβολή ακατέργαστων γραμμών (Gold Table)",
        "lbl_time": "Ημερομηνία / Ώρα (UTC)",
        "lbl_hour_day": "Ώρα Ημέρας (UTC)",
        "lbl_price": "Τιμή (EUR/MWh)",
        "lbl_avg_price": "Μέση Τιμή (EUR/MWh)",
        "lbl_country": "Χώρα",
        "lbl_ren_pct": "Μερίδιο ΑΠΕ (%)",
        "lbl_mw": "Παραγωγή (MW)",
        "lbl_source": "Πηγή",
        "lbl_share_pct": "Ποσοστό (%)",
        "lbl_trade_mw": "Διασυνοριακό Ισοζύγιο (MW) [+Εξαγ. / -Εισαγ.]",
        "lbl_wind_ms": "Άνεμος 100m (m/s)",
        "lbl_wind_mw": "Αιολική Παραγωγή (MW)",
        "lbl_rad": "Ηλιακή Ακτινοβολία (W/m²)",
        "lbl_solar_mw": "Ηλιακή Παραγωγή (MW)",
        "lbl_role": "Ρόλος Hub",
        "lbl_temp": "Μέση Θερμ. (°C)",
        "data_status": "🕒 **Εύρος Δεδομένων:** `{start}` → `{end}` (UTC) · Αυτόματη ενημέρωση κάθε μέρα μέσω GitHub Actions *(5 μέρες lag του Open-Meteo)*",
        "utc_hint": "🕒 Όλες οι ώρες είναι σε **UTC** (Χειμώνας: GR = UTC+2, DE/FR = UTC+1 | Καλοκαίρι: GR = UTC+3, DE/FR = UTC+2).",
        "help_avg_price": "Απλός μέσος όρος της ωριαίας χονδρικής τιμής ρεύματος (€/MWh) για τις επιλεγμένες χώρες και ημερομηνίες.",
        "help_neg_hours": "Συνολικές «χωρο-ώρες» με τιμή κάτω από 0 €/MWh (συμβαίνει όταν υπάρχει υπερπροσφορά από ΑΠΕ και το δίκτυο πληρώνει για απορρόφηση).",
        "help_ren_share": "Μέσο ωριαίο ποσοστό Ανανεώσιμων Πηγών (Ήλιος, Άνεμος, Υδροηλεκτρικά) στη συνολική παραγωγή.",
        "help_clean_share": "Μέσο ωριαίο ποσοστό καθαρής ενέργειας χαμηλών εκπομπών (ΑΠΕ + Πυρηνικά). Αναδεικνύει τον ρόλο των πυρηνικών στη Γαλλία.",
        "help_avg_temp": "Μέση ωριαία θερμοκρασία αποκλειστικά στα μεγάλα αστικά κέντρα ζήτησης (Αθήνα για GR, Φρανκφούρτη για DE, Παρίσι για FR).",
        "guide_title": "ℹ️ Οδηγός Dashboard (Τι δείχνουν τα KPIs, τα Tabs & η ώρα UTC)",
        "guide_body": """
Το dashboard εξετάζει **πώς ο καιρός και το ενεργειακό μείγμα (ήλιος, άνεμος, πυρηνικά, φυσικό αέριο) καθορίζουν τη χονδρική τιμή του ρεύματος** σε Ελλάδα (GR), Γερμανία (DE) και Γαλλία (FR).

**📊 Τα 5 KPIs**
* **Μέση Τιμή (€/MWh):** Ο μέσος όρος της χονδρικής τιμής για τα επιλεγμένα φίλτρα. Όταν επιλέγεις πάνω από 1 χώρα, από κάτω φαίνεται η ανάλυση ανά χώρα.
* **Ώρες Αρνητικής Τιμής:** Συνολικές ώρες (ανά χώρα) όπου η τιμή έπεσε κάτω από 0€ λόγω υπερπροσφοράς από ήλιο/άνεμο.
* **Ποσοστό ΑΠΕ vs Καθαρής Ενέργειας:** Οι ΑΠΕ περιλαμβάνουν Ήλιο, Άνεμο και Νερό. Η *Καθαρή Ενέργεια* προσθέτει τα **Πυρηνικά**, εξηγώντας γιατί η Γαλλία έχει πολύ χαμηλές εκπομπές CO₂.
* **Μέση Θερμοκρασία:** Υπολογίζεται μόνο από τα αστικά **demand hubs** (Αθήνα, Φρανκφούρτη, Παρίσι), όπου συγκεντρώνεται η ζήτηση για θέρμανση και ψύξη.

**🗂️ Τα 4 Tabs**
1. **Τιμές:** Εξέλιξη τιμών στον χρόνο, τυπικό 24ωρο προφίλ (μεσημεριανή πτώση από φωτοβολταϊκά vs απογευματινή κορυφή) και μεταβλητότητα (boxplot).
2. **Ενεργειακό Μείγμα:** Πορεία των ΑΠΕ, «ταυτότητα» παραγωγής 100% ανά χώρα, πώς το φυσικό αέριο καλύπτει τα κενά των ΑΠΕ, και καθαρές εισαγωγές/εξαγωγές (η γραμμή `0` χωρίζει εισαγωγείς από εξαγωγείς).
3. **Καιρός & Επίδραση:** Κάθε τελεία είναι 1 ώρα. Δείχνει πώς ο άνεμος στα 100μ και η ηλιακή ακτινοβολία μεταφράζονται σε MW, καθώς και το **Merit Order Effect** (περισσότερες ΑΠΕ → χαμηλότερη τιμή).
4. **Χάρτης Weather Hubs:** Παρουσιάζει τα 9 στοχευμένα σημεία μέτρησης (3 ανά χώρα: *Ζήτηση*, *Ήλιος*, *Άνεμος*) και τις μέσες καιρικές τους συνθήκες.

**🕒 Ώρα UTC**
Όλα τα δεδομένα είναι σε **UTC** για σωστή ευθυγράμμιση μεταξύ των χωρών χωρίς αλλαγές ώρας:
* **Ελλάδα (GR):** `UTC + 2` (χειμώνας) / `UTC + 3` (καλοκαίρι) — π.χ. `16:00 UTC` = `18:00` Ελλάδας τον Δεκέμβριο.
* **Γερμανία (DE) & Γαλλία (FR):** `UTC + 1` (χειμώνας) / `UTC + 2` (καλοκαίρι) — π.χ. `16:00 UTC` = `17:00` τοπική τον Δεκέμβριο.
""",
    },
    "DE": {
        "title": "⚡ EU Energie- & Wetteranalyse",
        "caption": "Energy-Charts & Open-Meteo | Neon Cloud PostgreSQL + dbt Gold Layer | GR • DE • FR",
        "no_data": "Keine Daten in gold.fct_energy_weather_hourly gefunden.",
        "filters": "Filter",
        "countries": "Länder",
        "date_range": "Zeitraum (UTC)",
        "resolution": "Zeitauflösung",
        "res_options": ["Tagesdurchschnitt", "Stündlich"],
        "day_type": "Tagestyp",
        "day_options": ["Alle", "Werktage", "Wochenenden"],
        "select_country_warn": "Wähle mindestens ein Land in der Seitenleiste aus.",
        "no_filtered_data": "Keine Einträge für die gewählten Filter gefunden.",
        "kpi_avg_price": "Ø Preis",
        "kpi_neg_hours": "Stunden mit Negativpreis",
        "kpi_ren_share": "Ø Erneuerbare",
        "kpi_clean_share": "Saubere Energie (EE+Kern.)",
        "kpi_avg_temp": "Ø Temp. Nachfrage-Hub",
        "insight": "💡 **Fazit:** Günstigster Markt: **{cheap_c}** ({cheap_v:.1f} €/MWh)  |  Höchster EE-Anteil: **{ren_c}** ({ren_v:.1f}%)  |  Spitzenstunde: **{peak_h:02d}:00 UTC**",
        "tabs": ["📈 Preise", "⚡ Energiemix", "🌤️ Wetter & Einfluss", "🗺️ Wetter-Hubs"],
        "view_select": "Ansicht wählen:",
        "price_views": ["Preistrend", "Stundenprofil (00–23h)", "Verteilung (Boxplot)"],
        "mix_views": ["Erneuerbare (%)", "Mix-Vergleich (100%)", "Erzeugung nach Quelle", "Stromhandel"],
        "weather_views": ["💨 Wind vs. Erzeugung", "☀️ Sonne vs. Erzeugung", "💶 Erneuerbare vs. Preis"],
        "mix_country_select": "Land auswählen:",
        "map_title": "Strategische Europäische Wetter-Hubs (9 Städte)",
        "exp_map_table": "📋 Zusammenfassung pro Wetter-Hub anzeigen",
        "exp_raw": "🔍 Rohdaten-Vorschau (Gold Table)",
        "lbl_time": "Datum / Zeit (UTC)",
        "lbl_hour_day": "Tagesstunde (UTC)",
        "lbl_price": "Preis (EUR/MWh)",
        "lbl_avg_price": "Ø Preis (EUR/MWh)",
        "lbl_country": "Land",
        "lbl_ren_pct": "Anteil Erneuerbarer (%)",
        "lbl_mw": "Erzeugung (MW)",
        "lbl_source": "Quelle",
        "lbl_share_pct": "Anteil (%)",
        "lbl_trade_mw": "Netto-Handel (MW) [+Export / -Import]",
        "lbl_wind_ms": "Wind 100m (m/s)",
        "lbl_wind_mw": "Windstrom (MW)",
        "lbl_rad": "Sonneneinstrahlung (W/m²)",
        "lbl_solar_mw": "Solarstrom (MW)",
        "lbl_role": "Hub-Rolle",
        "lbl_temp": "Ø Temp. (°C)",
        "data_status": "🕒 **Datenzeitraum:** `{start}` → `{end}` (UTC) · Tägliches Update via GitHub Actions *(5 Tage Open-Meteo-Archiv-Lag)*",
        "utc_hint": "🕒 Alle Zeitangaben sind in **UTC** (Winter: DE/FR = UTC+1, GR = UTC+2 | Sommer: DE/FR = UTC+2, GR = UTC+3).",
        "help_avg_price": "Einfacher Durchschnitt der stündlichen Großhandelsstrompreise (€/MWh) für die gewählten Länder und den Zeitraum.",
        "help_neg_hours": "Gesamtzahl der Länderstunden mit Preisen unter 0 €/MWh (tritt bei starkem Überangebot an Erneuerbaren auf).",
        "help_ren_share": "Durchschnittlicher stündlicher Anteil der Erneuerbaren (Solar, Wind, Wasser) an der Gesamtstromerzeugung.",
        "help_clean_share": "Durchschnittlicher stündlicher Anteil kohlenstoffarmer Energie (Erneuerbare + Kernkraft).",
        "help_avg_temp": "Durchschnittliche Stunden-Temperatur ausschließlich an den städtischen Nachfrage-Hubs (Athen, Frankfurt, Paris).",
        "guide_title": "ℹ️ Dashboard-Leitfaden (KPIs, Tabs & UTC-Zeitzone)",
        "guide_body": """
Dieses Dashboard zeigt, **wie Wetter und Energiemix (Solar, Wind, Kernkraft, Gas) die Großhandelsstrompreise** in Griechenland (GR), Deutschland (DE) und Frankreich (FR) beeinflussen.

**📊 Die 5 KPIs**
* **Durchschnittspreis (€/MWh):** Großhandelsdurchschnitt für die gewählten Filter (mit Länderaufschlüsselung bei Mehrfachauswahl).
* **Stunden mit Negativpreisen:** Summe der Länderstunden unter 0 € bei starkem Überangebot aus Wind/Solar.
* **Erneuerbare vs. Saubere Energie:** Erneuerbare umfassen Solar, Wind und Wasser; *Saubere Energie* schließt zusätzlich **Kernkraft** ein.
* **Durchschnittstemperatur:** Gemessen an den städtischen **Nachfrage-Hubs** (Athen, Frankfurt, Paris).

**🗂️ Die 4 Tabs**
1. **Preise:** Zeitverlauf, typisches 24h-Profil (Mittagstief durch Solar vs. Abendspitze) und Preisvolatilität (Boxplot).
2. **Energiemix:** Verlauf der Erneuerbaren, 100%-Erzeugungsmix pro Land, Ausgleich durch Erdgas sowie grenzüberschreitender Stromhandel (`0`-Linie).
3. **Wetter & Einfluss:** Jeder Punkt ist 1 Stunde – Zusammenhang von Wind (100m), Strahlung und dem **Merit-Order-Effekt** (mehr Erneuerbare → niedrigere Preise).
4. **Wetter-Hubs Karte:** Die 9 gezielten Messpunkte (je 3 pro Land für *Nachfrage*, *Solar* und *Wind*).

**🕒 Zeitzone (UTC)**
* **DE & FR:** `UTC + 1` (Winter) / `UTC + 2` (Sommer) — z. B. `16:00 UTC` = `17:00` MEZ.
* **GR:** `UTC + 2` (Winter) / `UTC + 3` (Sommer) — z. B. `16:00 UTC` = `18:00` OEZ.
""",
    },
    "FR": {
        "title": "⚡ Analyse Énergie & Météo UE",
        "caption": "Energy-Charts & Open-Meteo | Neon Cloud PostgreSQL + dbt Gold Layer | GR • DE • FR",
        "no_data": "Aucune donnée trouvée dans gold.fct_energy_weather_hourly.",
        "filters": "Filtres",
        "countries": "Pays",
        "date_range": "Période (UTC)",
        "resolution": "Résolution",
        "res_options": ["Moyenne Journalière", "Horaire"],
        "day_type": "Type de jour",
        "day_options": ["Tous", "Semaine", "Week-end"],
        "select_country_warn": "Sélectionnez au moins un pays dans la barre latérale.",
        "no_filtered_data": "Aucune donnée ne correspond aux filtres sélectionnés.",
        "kpi_avg_price": "Prix Moyen",
        "kpi_neg_hours": "Heures à Prix Négatif",
        "kpi_ren_share": "Part Renouvelable Moy.",
        "kpi_clean_share": "Énergie Propre (Ren+Nuc)",
        "kpi_avg_temp": "Temp. Moy. Hub Demande",
        "insight": "💡 **Synthèse :** Marché le moins cher : **{cheap_c}** ({cheap_v:.1f} €/MWh)  |  Plus forte part EnR : **{ren_c}** ({ren_v:.1f}%)  |  Heure de pointe : **{peak_h:02d}:00 UTC**",
        "tabs": ["📈 Prix", "⚡ Mix Énergétique", "🌤️ Météo & Impact", "🗺️ Hubs Météo"],
        "view_select": "Choisir la vue :",
        "price_views": ["Tendance des Prix", "Profil Horaire (00–23h)", "Distribution (Boxplot)"],
        "mix_views": ["Part Renouvelable (%)", "Comparaison Mix (100%)", "Production par Source", "Échanges Transfrontaliers"],
        "weather_views": ["💨 Vent vs Production", "☀️ Solaire vs Production", "💶 EnR vs Prix"],
        "mix_country_select": "Choisir un pays :",
        "map_title": "Hubs Météorologiques Stratégiques Européens (9 Villes)",
        "exp_map_table": "📋 Afficher le tableau récapitulatif par Hub",
        "exp_raw": "🔍 Aperçu des Données Brutes (Gold Table)",
        "lbl_time": "Date / Heure (UTC)",
        "lbl_hour_day": "Heure de la Journée (UTC)",
        "lbl_price": "Prix (EUR/MWh)",
        "lbl_avg_price": "Prix Moyen (EUR/MWh)",
        "lbl_country": "Pays",
        "lbl_ren_pct": "Part Renouvelable (%)",
        "lbl_mw": "Production (MW)",
        "lbl_source": "Source",
        "lbl_share_pct": "Part (%)",
        "lbl_trade_mw": "Solde Transfrontalier (MW) [+Export / -Import]",
        "lbl_wind_ms": "Vent 100m (m/s)",
        "lbl_wind_mw": "Production Éolienne (MW)",
        "lbl_rad": "Rayonnement Solaire (W/m²)",
        "lbl_solar_mw": "Production Solaire (MW)",
        "lbl_role": "Rôle du Hub",
        "lbl_temp": "Temp. Moy. (°C)",
        "data_status": "🕒 **Période couverte :** `{start}` → `{end}` (UTC) · Mise à jour quotidienne via GitHub Actions *(délai de 5 jours Open-Meteo)*",
        "utc_hint": "🕒 Toutes les heures sont en **UTC** (Hiver : FR/DE = UTC+1, GR = UTC+2 | Été : FR/DE = UTC+2, GR = UTC+3).",
        "help_avg_price": "Moyenne simple des prix horaires de gros de l'électricité (€/MWh) pour les pays et la période sélectionnés.",
        "help_neg_hours": "Nombre total d'heures-pays avec un prix inférieur à 0 €/MWh (surproduction renouvelable).",
        "help_ren_share": "Part horaire moyenne des énergies renouvelables (Solaire, Éolien, Hydraulique) dans la production totale.",
        "help_clean_share": "Part horaire moyenne d'énergie bas-carbone (Renouvelables + Nucléaire).",
        "help_avg_temp": "Température horaire moyenne mesurée uniquement aux pôles de demande urbains (Athènes, Francfort, Paris).",
        "guide_title": "ℹ️ Guide du tableau de bord (KPIs, Onglets & UTC)",
        "guide_body": """
Ce tableau de bord analyse **comment la météo et le mix électrique (solaire, éolien, nucléaire, gaz) influencent les prix de gros de l'électricité** en Grèce (GR), Allemagne (DE) et France (FR).

**📊 Les 5 KPIs**
* **Prix moyen (€/MWh) :** Moyenne du marché de gros pour les filtres sélectionnés (avec détail par pays).
* **Heures à prix négatif :** Total d'heures-pays sous 0 € lors des pics de production renouvelable.
* **Renouvelables vs Énergie propre :** Les renouvelables couvrent Solaire, Éolien et Hydraulique ; *l'Énergie propre* ajoute le **Nucléaire**.
* **Température moyenne :** Mesurée aux **pôles de demande** urbains (Athènes, Francfort, Paris).

**🗂️ Les 4 Onglets**
1. **Prix :** Évolution temporelle, profil horaire sur 24h (creux solaire à midi vs pic du soir) et volatilité (boxplot).
2. **Mix énergétique :** Part des renouvelables, mix à 100 % par pays, rôle d'appoint du gaz et échanges transfrontaliers (ligne `0`).
3. **Météo & Impact :** Chaque point = 1 heure. Corrélation vent (100m)/rayonnement avec la production et **effet Merit Order** (plus de renouvelables → prix plus bas).
4. **Carte des hubs météo :** Les 9 points de mesure ciblés (3 par pays : *Demande*, *Solaire*, *Éolien*).

**🕒 Fuseau horaire (UTC)**
* **FR & DE :** `UTC + 1` (hiver) / `UTC + 2` (été) — ex. `16:00 UTC` = `17:00` heure locale en décembre.
* **GR :** `UTC + 2` (hiver) / `UTC + 3` (été) — ex. `16:00 UTC` = `18:00` heure locale en décembre.
""",

    },
}