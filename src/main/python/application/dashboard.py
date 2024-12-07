from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import logging

from src.main.python.application.data_loader import data

logger = logging.getLogger('dashboard')

# Dash-App initialisieren
app = Dash()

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
    logger.info(f"Zeitraum gefiltert von {start_date} bis {end_date}")

    # Filter anwenden für Unfalltypen
    if selected_types:
        logger.info(f"Filtere auf Unfalltypen: {selected_types}")
        filtered_data = filtered_data[filtered_data['Unfalltyp_Label'].isin(selected_types)]
    else:
        logger.info("Keine Filter auf Unfalltypen angewendet.")

    # Filter anwenden für Fahrzeugtypen
    if selected_vehicle_types:
        logger.info(f"Filtere auf Fahrzeugtypen: {selected_vehicle_types}")
        filtered_data = filtered_data[filtered_data[selected_vehicle_types].eq(1).any(axis=1)]
    else:
        logger.info("Keine Filter auf Fahrzeugtypen angewendet.")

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
