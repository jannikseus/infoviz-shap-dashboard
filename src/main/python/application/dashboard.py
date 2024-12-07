from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import logging.config
import plotly.graph_objects as go
import numpy as np

from src.main.python.application.data_loader import data, base_values_klasse_0, shap_values_klasse_0, \
    feature_names_klasse_0

logger = logging.getLogger('dashboard')

# Dash-App initialisieren
app = Dash()

# App-Layout
attributes = [
    "IstRad", "IstPKW", "IstFuss", "IstKrad", "IstSonstig",
    "TagKategorie", "Monat", "Stunde", "Unfallart", "Unfalltyp",
    "Lichtverhältnisse", "Straßenverhältnisse", "Straßenart"
]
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
    # SHAP Waterfall Section
    html.H3("SHAP Waterfall Plot", style={'margin-top': '40px'}),
    # Dropdown to select sample index
    html.Div([
        html.Label("Select Sample Index:", style={'font-weight': 'bold'}),
        dcc.Dropdown(
            id='sample-index-dropdown',
            options=[{'label': f'Sample {i}', 'value': i} for i in range(len(data))],
            placeholder="Select a sample index",
            style={'width': '50%', 'margin-bottom': '20px'}
        )
    ], style={'text-align': 'center'}),

    # Checklist to select features
    html.Div([
        html.Label("Select Features to Display:", style={'font-weight': 'bold'}),
        dcc.Checklist(
            id='feature-checklist',
            options=[{'label': col, 'value': col} for col in attributes],
            value=attributes,  # Default selected features
            inline=True,
            style={'margin-bottom': '20px'}
        )
    ], style={'text-align': 'center'}),

    # SHAP waterfall plot
    html.Div([
        dcc.Graph(id='shap-waterfall')
    ], style={'margin': '20px'}),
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


@app.callback(
    Output('shap-waterfall', 'figure'),
    [Input('sample-index-dropdown', 'value'),
     Input('feature-checklist', 'value')]  # Ensure feature-checklist is passed as input
)
def update_shap_waterfall(sample_index, selected_features):
    """
    Callback to update the SHAP waterfall plot based on the selected sample and filtered features.
    """
    if sample_index is None or not selected_features:
        return go.Figure()

    # Get the SHAP values and base value for the selected sample
    row = data.iloc[sample_index]
    shap_values = [row[f"SHAP_0_{col}"] for col in selected_features]
    base_value = row["Base-Value Klasse 0"]

    # Compute cumulative values for SHAP waterfall (base + incremental changes)
    cumulative_values = [base_value]
    for value in shap_values:
        cumulative_values.append(cumulative_values[-1] + value)

    # Create the figure
    fig = go.Figure()

    # Add house-shaped bars for each SHAP value
    for i, (shap_value, base) in enumerate(zip(shap_values, cumulative_values[:-1])):
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        # Rectangle (base of the house)
        fig.add_shape(
            type="rect",
            x0=i - 0.3,  # Rectangle left
            x1=i + 0.3,  # Rectangle right
            y0=min(base, end),  # Rectangle bottom (smallest y-value)
            y1=max(base, end),  # Rectangle top (largest y-value)
            fillcolor=color,
            line=dict(color=color)
        )

        # Triangle (roof of the house)
        fig.add_trace(go.Scatter(
            x=[i - 0.3, i, i + 0.3],  # Triangle points: left, tip, right
            y=[
                max(base, end) if shap_value > 0 else min(base, end),
                max(base, end) + height if shap_value > 0 else min(base, end) - height,
                max(base, end) if shap_value > 0 else min(base, end)
            ],
            fill="toself",
            fillcolor=color,
            line=dict(color=color),
            mode="lines",
            showlegend=False
        ))

    # Add cumulative value points as text annotations
    fig.add_trace(go.Scatter(
        x=list(range(len(shap_values) + 1)),
        y=cumulative_values,
        mode="markers+text",
        text=[f"{val:.2f}" for val in cumulative_values],
        textposition="top center",
        marker=dict(size=1, color='rgba(0,0,0,0)'),  # Make the markers invisible
        showlegend=False
    ))

    # Update layout for readability
    fig.update_layout(
        title=f"SHAP Waterfall Plot for Sample {sample_index}",
        xaxis=dict(
            title="Features",
            tickvals=list(range(len(selected_features))),
            ticktext=selected_features
        ),
        yaxis=dict(title="SHAP Value Contribution to Prediction"),
        showlegend=False,
    )

    return fig
