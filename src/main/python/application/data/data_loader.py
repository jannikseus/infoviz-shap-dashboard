from operator import index

import pandas as pd
import logging.config

logger = logging.getLogger('dashboard')

file_path = r"data/Verkehrsunfalldaten.csv"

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


def get_shap_columns(shap_class=-1, mode='trim'):
    if mode == 'trim':
        if shap_class in [0, 1, 2]:
            return [col[7:] for col in data.columns if f'SHAP_{shap_class}' in col]
        else:
            return [col for col in data.columns if 'SHAP_' in col]
    elif mode == 'full':
        if shap_class in [0, 1, 2]:
            return [col[7:] for col in data.columns if f'SHAP_{shap_class}' in col]
        else:
            return [col for col in data.columns if 'SHAP_' in col]


# Calculate the average for the specified shap_columns
shap_columns = get_shap_columns(shap_class=-1, mode='full')
shap_mean_series = data.copy()[shap_columns].mean()

shap_data = data.copy()[shap_columns]
shap_data.loc['mean_row'] = shap_mean_series

shap_classes = ['Base-Value Klasse 0', 'Base-Value Klasse 1', 'Base-Value Klasse 2']

# App-Layout
attributes = [
    "IstRad", "IstPKW", "IstFuss", "IstKrad", "IstSonstig",
    "TagKategorie", "Monat", "Stunde", "Unfallart", "Unfalltyp",
    "Lichtverhältnisse", "Straßenverhältnisse", "Straßenart"
]
