import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

# Daten laden und bereinigen
file_path = r"C:\Users\User\Desktop\infoviz\data\Verkehrsunfalldaten.csv"  # Pfad zur hochgeladenen Datei
data = pd.read_csv(file_path, delimiter=';')

# Latitude und Longitude bereinigen
data['Latitude'] = data['Latitude'].str.replace(',', '.').astype(float)
data['Longitude'] = data['Longitude'].str.replace(',', '.').astype(float)

# Mapping für Unfalltypen (leserlichere Darstellung)
unfalltyp_map = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}
data['Unfalltyp_Label'] = data['Unfalltyp'].map(unfalltyp_map)

# Datum in DateTime umwandeln (Jahr, Monat, und Tag auf 1 setzen)
data['Datum'] = pd.to_datetime(data['Jahr'].astype(str) + '-' + data['Monat'].astype(str) + '-01', errors='coerce')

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
    dcc.Graph(id='heatmap'),
    
    # Bereich für das Tortendiagramm
    dcc.Graph(id='pie-chart', style={'margin-top': '20px'})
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
    
    # Filter anwenden für Unfalltypen
    if selected_types:
        filtered_data = filtered_data[filtered_data['Unfalltyp_Label'].isin(selected_types)]

    # Filter anwenden für Fahrzeugtypen
    if selected_vehicle_types:
        filtered_data = filtered_data[filtered_data[selected_vehicle_types].eq(1).any(axis=1)]
    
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

# Callback für das Tortendiagramm basierend auf Lasso-Auswahl
@app.callback(
    Output('pie-chart', 'figure'),
    Input('heatmap', 'selectedData')
)
def update_pie_chart(selectedData):
    if selectedData is None:
        return px.pie(
            values=[1], names=["Bitte wähle Punkte aus"],
            title="Keine Auswahl getroffen"
        )
    
    # Extrahiert die Indizes der ausgewählten Punkte
    points = selectedData['points']
    indices = [point['pointIndex'] for point in points]
    selected_rows = data.iloc[indices]
    
    # Tortendiagramm für Unfalltypen erstellen
    fig = px.pie(
        selected_rows,
        names='Unfalltyp_Label',
        title="Verteilung der Unfalltypen in der Auswahl",
        hole=0.3  # Für ein Donut-Chart
    )
    return fig

# Server starten
if __name__ == '__main__':
    app.run_server(debug=True)
