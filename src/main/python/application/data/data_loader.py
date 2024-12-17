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

logger.info("Lade die Datei...")

# Mapping für Unfalltypen (leserlichere Darstellung)
logger.info("\nErstelle lesbare Labels für Unfalltypen...")
data['Unfalltyp_Label'] = data['Unfalltyp'].map(unfalltyp_map)

# Überblick über die Datenstruktur
logger.info("\nDatenübersicht:")
logger.info(data.info())

# Datum in DateTime umwandeln (Jahr, Monat, und Tag auf 1 setzen)
logger.info("\nUmwandlung der Datumsspalte...")
# Manuelles Erstellen des Datums
data['Datum'] = pd.to_datetime(data['Jahr'].astype(str) + '-' + data['Monat'].astype(str) + '-01', errors='coerce')
logger.info("Datumsspalte (erste 2 Zeilen):")
logger.info(data[['Jahr', 'Monat', 'Datum']].head(2))


def get_shap_column_names(shap_class=None, include_base=True):
    # 1. get_shap_column_names(shap_class=None, mode='full') -> returns SHAP column names (all classes, base value included)
    # 2. get_shap_column_names(shap_class=None, mode='trim') -> returns SHAP column names (for all classes, base value included)
    # 3. get_shap_column_names(shap_class=x, mode='full') -> returns all SHAP column names (for class x, base value excluded)
    # 4. get_shap_column_names(shap_class=x, mode='trim') -> returns SHAP column names (for class x, base value excluded)

    if include_base:
        if shap_class in [0, 1, 2]:  # single class, base value included
            return [f"Base-Value Klasse {shap_class}"] + [col for col in data.columns if f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value included
            return [col for col in data.columns if 'SHAP_' in col or 'Base-Value' in col]
    else:
        if shap_class in [0, 1, 2]:  # single class, base value excluded
            return [col for col in data.columns if f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value excluded
            return [col for col in data.columns if 'SHAP_' in col]


# Calculate the average for the specified shap_columns
shap_columns = get_shap_column_names(shap_class=None, include_base=True)
shap_columns_no_base = get_shap_column_names(shap_class=None, include_base=True)
shap_mean_series = data.copy()[shap_columns_no_base].mean()

shap_data = data.copy()[shap_columns]
shap_data.loc['mean_row'] = shap_mean_series

shap_classes = ['Base-Value Klasse 0', 'Base-Value Klasse 1', 'Base-Value Klasse 2']

# App-Layout
attributes = [
    "IstRad", "IstPKW", "IstFuss", "IstKrad", "IstSonstig",
    "TagKategorie", "Monat", "Stunde", "Unfallart", "Unfalltyp",
    "Lichtverhältnisse", "Straßenverhältnisse", "Straßenart"
]
