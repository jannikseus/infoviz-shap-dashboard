import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

# Datei-Pfad
file_path = r"C:\Users\User\Desktop\infoviz\semesterprojekt\res\Verkehrsunfalldaten.csv"

# Daten laden und bereinigen
data = pd.read_csv(file_path, delimiter=';')
data['Latitude'] = data['Latitude'].str.replace(',', '.').astype(float)
data['Longitude'] = data['Longitude'].str.replace(',', '.').astype(float)

# Mapping für Unfalltypen (leserlichere Darstellung)
unfalltyp_map = {
    1: "Fahrunfall", 2: "Abbiegeunfall", 3: "Einbiegen/Kreuzen-Unfall",
    4: "Überschreiten-Unfall", 5: "Ruhender Verkehr", 6: "Längsverkehr",
    7: "Sonstiger Unfall"
}
data['Unfalltyp_Label'] = data['Unfalltyp'].map(unfalltyp_map)

# Dash-App initialisieren
app = Dash(__name__)

# App-Layout
app.layout = html.Div([
    html.H1("Dashboard: Verkehrsunfalldaten"),
    dcc.Dropdown(
        id='unfalltyp-filter',
        options=[{'label': label, 'value': label} for label in data['Unfalltyp_Label'].unique()],
        placeholder="Wähle einen Unfalltyp aus",
        multi=True,
        style={'margin-bottom': '20px'}
    ),
    dcc.Graph(id='heatmap')
])

# Callback für die interaktive Heatmap
@app.callback(
    Output('heatmap', 'figure'),
    Input('unfalltyp-filter', 'value')
)
def update_heatmap(selected_types):
    # Filter anwenden
    if selected_types:
        filtered_data = data[data['Unfalltyp_Label'].isin(selected_types)]
    else:
        filtered_data = data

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
            'Straßenverhältnisse': True
        }
    )
    return fig

# Server starten
if __name__ == '__main__':
    app.run_server(debug=True)
