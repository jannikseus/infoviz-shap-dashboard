import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

# Datei-Pfad
file_path = r"C:\Users\User\Desktop\infoviz\data\Verkehrsunfalldaten.csv"

# Daten laden und bereinigen
print("Lade die Datei...")
data = pd.read_csv(file_path, delimiter=';')
print("Erste 2 Zeilen der Rohdaten:")
print(data.head(2))  # Zeigt die ersten 2 Zeilen der Daten

# Latitude und Longitude bereinigen
print("\nKonvertiere Latitude und Longitude...")
data['Latitude'] = data['Latitude'].str.replace(',', '.').astype(float)
data['Longitude'] = data['Longitude'].str.replace(',', '.').astype(float)

print("Erste 2 Zeilen nach der Bereinigung:")
print(data[['Latitude', 'Longitude']].head(2))  # Zeigt bereinigte Spalten

# Mapping für Unfalltypen (leserlichere Darstellung)
print("\nErstelle lesbare Labels für Unfalltypen...")
unfalltyp_map = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}
data['Unfalltyp_Label'] = data['Unfalltyp'].map(unfalltyp_map)
print("Unfalltypen (erste 2 Einträge):")
print(data[['Unfalltyp', 'Unfalltyp_Label']].head(2))  # Zeigt den Mapping-Erfolg

# Überblick über die Datenstruktur
print("\nDatenübersicht:")
print(data.info())

# Datum in DateTime umwandeln (Jahr, Monat, und Tag auf 1 setzen)
print("\nUmwandlung der Datumsspalte...")
# Manuelles Erstellen des Datums
data['Datum'] = pd.to_datetime(data['Jahr'].astype(str) + '-' + data['Monat'].astype(str) + '-01', errors='coerce')
print("Datumsspalte (erste 2 Zeilen):")
print(data[['Jahr', 'Monat', 'Datum']].head(2))

# Dash-App initialisieren
app = Dash(__name__)

# App-Layout
app.layout = html.Div([
    html.H1("Dashboard: Verkehrsunfalldaten"),
    
    # DatePickerRange für Zeitraum
    dcc.DatePickerRange(
        id='date-range-picker',
        start_date=data['Datum'].min().date(),
        end_date=data['Datum'].max().date(),
        display_format='DD.MM.YYYY',
        style={'margin-bottom': '20px'}
    ),
    
    # Dropdown für Unfalltypen
    dcc.Dropdown(
        id='unfalltyp-filter',
        options=[{'label': label, 'value': label} for label in data['Unfalltyp_Label'].unique()],
        placeholder="Wähle einen Unfalltyp aus",
        multi=True,
        style={'margin-bottom': '20px'}
    ),
    
    # Dropdown für Fahrzeugtypen
    dcc.Dropdown(
        id='vehicle-type-filter',
        options=[
            {'label': 'Fahrrad', 'value': 'IstRad'},
            {'label': 'PKW', 'value': 'IstPKW'},
            {'label': 'Fußgänger', 'value': 'IstFuss'},
            {'label': 'Kraftrad', 'value': 'IstKrad'},
            {'label': 'Sonstiges', 'value': 'IstSonstig'}
        ],
        placeholder="Wähle Fahrzeugtyp aus",
        multi=True,
        style={'margin-bottom': '20px'}
    ),
    
    # Heatmap anzeigen
    dcc.Graph(id='heatmap')
])

# Callback für die interaktive Heatmap mit Datumsauswahl und Fahrzeugtyp
@app.callback(
    Output('heatmap', 'figure'),
    [Input('unfalltyp-filter', 'value'),
     Input('vehicle-type-filter', 'value'),
     Input('date-range-picker', 'start_date'),
     Input('date-range-picker', 'end_date')]
)
def update_heatmap(selected_types, selected_vehicle_types, start_date, end_date):
    # Daten nach Zeitraum filtern
    filtered_data = data[(data['Datum'] >= start_date) & (data['Datum'] <= end_date)]
    print(f"Zeitraum gefiltert von {start_date} bis {end_date}")

    # Filter anwenden für Unfalltypen
    if selected_types:
        print(f"Filtere auf Unfalltypen: {selected_types}")
        filtered_data = filtered_data[filtered_data['Unfalltyp_Label'].isin(selected_types)]
    else:
        print("Keine Filter auf Unfalltypen angewendet.")

    # Filter anwenden für Fahrzeugtypen
    if selected_vehicle_types:
        print(f"Filtere auf Fahrzeugtypen: {selected_vehicle_types}")
        filtered_data = filtered_data[filtered_data[selected_vehicle_types].eq(1).any(axis=1)]
    else:
        print("Keine Filter auf Fahrzeugtypen angewendet.")
    
    # Heatmap erstellen
    fig = px.scatter_mapbox(
        filtered_data,
        lat='Latitude',
        lon='Longitude',
        color='Unfalltyp_Label',
        size_max=15,
        zoom=10,
        mapbox_style="carto-positron",
        title="Verkehrsunfälle nach Typen",
        hover_data={
            'Unfalltyp_Label': True,
            'Lichtverhältnisse': True,
            'Straßenverhältnisse': True,
            'Monat': True,
            'Stunde': True
        }
    )
    return fig

# Server starten
if __name__ == '__main__':
    print("\nStarte die Dash-App...")
    app.run_server(debug=True)
