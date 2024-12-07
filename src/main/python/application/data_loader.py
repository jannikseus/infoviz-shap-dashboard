import pandas as pd
import logging.config

logger = logging.getLogger('dashboard')

file_path = r"../../../../data/Verkehrsunfalldaten.csv"
data = pd.read_csv(file_path, delimiter=';', decimal=',')
unfalltyp_map = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}
# Datei-Pfad

# Daten laden und bereinigen
logger.info("Lade die Datei...")
logger.info("Erste 2 Zeilen der Rohdaten:")
logger.info(data.head(2))  # Zeigt die ersten 2 Zeilen der Daten

logger.info("Erste 2 Zeilen nach der Bereinigung:")
logger.info(data[['Latitude', 'Longitude']].head(2))  # Zeigt bereinigte Spalten

# Mapping für Unfalltypen (leserlichere Darstellung)
logger.info("\nErstelle lesbare Labels für Unfalltypen...")
data['Unfalltyp_Label'] = data['Unfalltyp'].map(unfalltyp_map)
logger.info("Unfalltypen (erste 2 Einträge):")
logger.info(data[['Unfalltyp', 'Unfalltyp_Label']].head(2))  # Zeigt den Mapping-Erfolg

# Überblick über die Datenstruktur
logger.info("\nDatenübersicht:")
logger.info(data.info())

# Datum in DateTime umwandeln (Jahr, Monat, und Tag auf 1 setzen)
logger.info("\nUmwandlung der Datumsspalte...")
# Manuelles Erstellen des Datums
data['Datum'] = pd.to_datetime(data['Jahr'].astype(str) + '-' + data['Monat'].astype(str) + '-01', errors='coerce')
logger.info("Datumsspalte (erste 2 Zeilen):")
logger.info(data[['Jahr', 'Monat', 'Datum']].head(2))

# Extract SHAP values and base value for Klasse 0
shap_columns_klasse_0 = ['SHAP_0_IstRad', 'SHAP_0_IstPKW', 'SHAP_0_IstFuss',
                         'SHAP_0_IstKrad', 'SHAP_0_IstSonstig', 'SHAP_0_TagKategorie',
                         'SHAP_0_Monat', 'SHAP_0_Stunde', 'SHAP_0_Unfallart',
                         'SHAP_0_Unfalltyp', 'SHAP_0_Lichtverhältnisse',
                         'SHAP_0_Straßenverhältnisse', 'SHAP_0_Straßenart']

base_values_klasse_0 = data['Base-Value Klasse 0']
shap_values_klasse_0 = data[shap_columns_klasse_0]

# Store feature names for Klasse 0
feature_names_klasse_0 = [col.replace('SHAP_0_', '') for col in shap_columns_klasse_0]

# App-Layout
attributes = [
    "IstRad", "IstPKW", "IstFuss", "IstKrad", "IstSonstig",
    "TagKategorie", "Monat", "Stunde", "Unfallart", "Unfalltyp",
    "Lichtverhältnisse", "Straßenverhältnisse", "Straßenart"
]
