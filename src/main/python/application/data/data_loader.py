import sys

import pandas as pd
import logging.config

logger = logging.getLogger('dashboard')

UNFALLTYP_MAPPING = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}

STRASSENART_MAPPING = {
    0: 'unclassified', 1: 'primary', 2: 'secondary', 3: 'residential', 4: 'motorway', 5: 'motorway_link', 6: 'path',
    7: 'track', 8: 'trunk', 9: 'trunk_link', 10: 'construction'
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
SHAP_CLASSES = ['Base-Value Klasse 0', 'Base-Value Klasse 1', 'Base-Value Klasse 2']


def get_shap_column_names(data, shap_class=None, include_base=True):
    # 1. get_shap_column_names(shap_class=None, mode='full') -> returns SHAP column names (all classes, base value included)
    # 2. get_shap_column_names(shap_class=None, mode='trim') -> returns SHAP column names (for all classes, base value included)
    # 3. get_shap_column_names(shap_class=x, mode='full') -> returns all SHAP column names (for class x, base value excluded)
    # 4. get_shap_column_names(shap_class=x, mode='trim') -> returns SHAP column names (for class x, base value excluded)

    if include_base:
        if shap_class in [0, 1, 2]:  # single class, base value included
            return [f"Base-Value Klasse {shap_class}"] + [col for col in data.columns if
                                                          f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value included
            return [col for col in data.columns if 'SHAP_' in col or 'Base-Value' in col]
    else:
        if shap_class in [0, 1, 2]:  # single class, base value excluded
            return [col for col in data.columns if f'SHAP_{shap_class}_' in col]
        else:  # all classes, base value excluded
            return [col for col in data.columns if 'SHAP_' in col]




class CrashData:
    def __init__(self, csvfile='data/Verkehrsunfalldaten.csv'):
        try:
            self.df = pd.read_csv(csvfile, delimiter=';', decimal=',')
            self.df['Datum'] = pd.to_datetime(self.df['Jahr'].astype(str) + '-' + self.df['Monat'].astype(str) + '-01',
                                              errors='coerce')
            self.df['Unfalltyp_Label'] = self.df['Unfalltyp'].map(UNFALLTYP_MAPPING)
            self.df['Straßenart'] = self.df['Straßenart'].map(STRASSENART_MAPPING)


        except Exception as ex:
            sys.exit('Unable to load data file')
        self.year_min, self.year_max = self.df['Jahr'].min().item(), self.df['Jahr'].max().item()
        self.center_long, self.center_lat = self.df['Longitude'].mean().item(), self.df[
            'Latitude'].mean().item()
        self.crashtype_list = self.df['Unfalltyp_Label'].unique().tolist()

        self.shap_columns = get_shap_column_names(self.df, shap_class=None, include_base=True)
        self.shap_columns_no_base = get_shap_column_names(self.df, shap_class=None, include_base=True)
        self.shap_data = self.df.copy()[self.shap_columns]

crash_data = CrashData()
