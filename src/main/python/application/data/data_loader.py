import sys

import pandas as pd
import logging.config

logger = logging.getLogger('dashboard')

UNFALLTYP_MAPPING = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}

UNFALLART_MAPPING = {
    1: "Zusammenstoß mit anfahrendem/anhaltendem/ruhendem Fahrzeug",
    2: "Zusammenstoß mit vorausfahrendem/wartendem Fahrzeug",
    3: "Zusammenstoß mit seitlich in gleicher Richtung fahrendem Fahrzeug",
    4: "Zusammenstoß mit entgegenkommendem Fahrzeug",
    5: "Zusammenstoß mit einbiegendem/kreuzendem Fahrzeug",
    6: "Zusammenstoß zwischen Fahrzeug und Fußgänger",
    7: "Aufprall auf Fahrbahnhindernis",
    8: "Abkommen von Fahrbahn nach rechts",
    9: "Abkommen von Fahrbahn nach links",
    0: "Unfall anderer Art"
}

STRASSENART_MAPPING = {
    0: 'unclassified', 1: 'primary', 2: 'secondary', 3: 'residential', 4: 'motorway', 5: 'motorway_link', 6: 'path',
    7: 'track', 8: 'trunk', 9: 'trunk_link', 10: 'construction'
}

LICHTVERHAELTNISSE_MAPPING = {
    0: "Tageslicht",
    1: "Dämmerung",
    2: "Dunkelheit",
}

STRASSENVERHAELTNISSE_MAPPING = {
    0: "trocken",
    1: "nass, feucht, schlüpfrig",
    2: "winterglatt",
}

COLOR_MAPPING = {
    "Fahrunfall": "#1f77b4",  # Blue
    "Abbiegeunfall": "#ff7f0e",  # Orange
    "Einbiegen / Kreuzen-Unfall": "#2ca02c",  # Green
    "Überschreiten-Unfall": "#d62728",  # Red
    "Unfall durch ruhenden Verkehr": "#9467bd",  # Purple
    "Unfall im Längsverkehr": "#8c564b",  # Brown
    "sonstiger Unfall": "#e377c2"  # Pink
}
FEATURES = [
    "IstRad", "IstPKW", "IstFuss", "IstKrad", "IstSonstig",
    "TagKategorie", "Monat", "Stunde", "Unfallart", "Unfalltyp",
    "Lichtverhältnisse", "Straßenverhältnisse", "Straßenart"
]

SHAP_FEATURES_COLOR_MAP = {
    "IstRad": "#1f77b4",  # Dark Blue
    "IstPKW": "#3368a8",  # Slightly lighter blue
    "IstFuss": "#4d8ac4",  # Medium Blue
    "IstKrad": "#6ea9db",  # Lighter Blue
    "IstSonstig": "#93c1e4",  # Slightly lighter, but still distinct Blue

    "TagKategorie": "#ff7f0e",  # Deep Orange
    "Monat": "#ff9b4b",  # Medium Orange
    "Stunde": "#ffb87f",  # Soft Orange

    "Unfallart": "#2ca02c",  # Deep Green
    "Unfalltyp": "#73d373",  # Light Green

    "Lichtverhältnisse": "#d62728",  # Intense Red
    "Straßenverhältnisse": "#e96161",  # Medium Red
    "Straßenart": "#f2a6a6"  # Pale Red
}

SHAP_CLASSES = ['Base-Value Klasse 0', 'Base-Value Klasse 1', 'Base-Value Klasse 2']


def get_shap_column_names(data, shap_class=None, include_base=True, include_geo=False):
    # 1. get_shap_column_names(shap_class=None, mode='full') -> returns SHAP column names (all classes, base value included)
    # 2. get_shap_column_names(shap_class=None, mode='trim') -> returns SHAP column names (for all classes, base value included)
    # 3. get_shap_column_names(shap_class=x, mode='full') -> returns all SHAP column names (for class x, base value excluded)
    # 4. get_shap_column_names(shap_class=x, mode='trim') -> returns SHAP column names (for class x, base value excluded)
    cols = []
    if include_base:
        if shap_class in [0, 1, 2]:  # single class, base value included
            cols = [f"Base-Value Klasse {shap_class}"] + [col for col in data.columns if
                                                          f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value included
            cols = [col for col in data.columns if 'SHAP_' in col or 'Base-Value' in col]
    else:
        if shap_class in [0, 1, 2]:  # single class, base value excluded
            cols = [col for col in data.columns if f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value excluded
            cols = [col for col in data.columns if 'SHAP_' in col]
    if include_geo:
        cols += ['Longitude', 'Latitude']
    return cols


class CrashData:
    def __init__(self, csvfile='data/Verkehrsunfalldaten.csv'):
        try:
            self.df = pd.read_csv(csvfile, delimiter=';', decimal=',')
            self.df['Datum'] = pd.to_datetime(self.df['Jahr'].astype(str) + '-' + self.df['Monat'].astype(str) + '-01',
                                              errors='coerce')
            self.df['Unfalltyp_Label'] = self.df['Unfalltyp'].map(UNFALLTYP_MAPPING)
            self.df['Unfallart_Label'] = self.df['Unfallart'].map(UNFALLART_MAPPING)
            self.df['Lichtverhältnisse_Label'] = self.df['Lichtverhältnisse'].map(LICHTVERHAELTNISSE_MAPPING)
            self.df['Straßenverhältnisse_Label'] = self.df['Straßenverhältnisse'].map(STRASSENVERHAELTNISSE_MAPPING)
            self.df['Straßenart_Label'] = self.df['Straßenart']
            self.df['Straßenart'] = self.df['Straßenart_Label'].map(STRASSENART_MAPPING)


        except Exception as ex:
            sys.exit('Unable to load data file')
        self.date_min, self.date_max = self.df['Datum'].min(), self.df['Datum'].max()
        self.center_long, self.center_lat = self.df['Longitude'].mean().item(), self.df[
            'Latitude'].mean().item()
        self.crashtype_list = self.df['Unfalltyp_Label'].unique().tolist()
        self.crashkind_list = self.df['Unfallart_Label'].unique().tolist()
        self.lightconditions_list = self.df['Lichtverhältnisse_Label'].unique().tolist()
        self.streetconditions_list = self.df['Straßenverhältnisse_Label'].unique().tolist()
        self.streettype_list = self.df['Straßenart_Label'].unique().tolist()

        self.shap_columns = get_shap_column_names(self.df, shap_class=None, include_base=True)
        self.shap_columns_no_base = get_shap_column_names(self.df, shap_class=None, include_base=True)
        self.shap_data = self.df.copy()[self.shap_columns]


crash_data = CrashData()
