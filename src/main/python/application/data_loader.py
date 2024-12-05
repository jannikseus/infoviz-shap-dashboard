import pandas as pd
import logging

logger = logging.getLogger('dashboard')

file_path = r"../../../../data/Verkehrsunfalldaten.csv"
data = pd.read_csv(file_path, delimiter=';')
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

# Latitude und Longitude bereinigen
logger.info("\nKonvertiere Latitude und Longitude...")
data['Latitude'] = data['Latitude'].str.replace(',', '.').astype(float)
data['Longitude'] = data['Longitude'].str.replace(',', '.').astype(float)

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
