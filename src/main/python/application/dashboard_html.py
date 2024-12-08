from dash import dcc, html

from src.main.python.application.data_loader import data, attributes, shap_classes


def get_dashboard_html():
    return html.Div([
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
        dcc.Dropdown(
            id='shap-target-dropdown',
            options=[{'label': f'Shap class {i}', 'value': i} for i in range(len(shap_classes))],
            placeholder="Select a shap value target class",
            style={'width': '50%', 'margin-bottom': '20px'}
        ),
        html.Div([
            html.Label("Select Sample Index:", style={'font-weight': 'bold'}),
            dcc.Dropdown(
                id='sample-index-dropdown',
                options=[{'label': f'Sample {i}', 'value': i} for i in range(len(data))],
                placeholder="Select a sample index",
                style={'width': '50%', 'margin-bottom': '20px'}
            )
        ]),

        # Checklist to select features
        html.Div([
            html.Label("Select Features to Display:", style={'font-weight': 'bold'}),
            dcc.Dropdown(
                id="feature-dropdown",
                options=[{'label': col, 'value': col} for col in attributes],
                multi=True,
                value=attributes,  # Default selected features
                placeholder="Select features"
            ),
        ]),

        # SHAP waterfall plot
        html.Div([
            dcc.Graph(id='shap-waterfall')
        ], style={'margin': '20px'}),
    ])
