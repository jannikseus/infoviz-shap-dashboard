from dash import dcc, html
from dash.html import Div

from src.main.python.application.data.data_loader import data, attributes, shap_classes

date_picker_range = dcc.DatePickerRange(id='date-range-picker', start_date=data['Datum'].min().date(),
                                        end_date=data['Datum'].max().date(), display_format='DD.MM.YYYY',
                                        style={'margin-bottom': '20px'})
dropdown_crash_types = dcc.Dropdown(id='unfalltyp-filter',
                                    options=[{'label': label, 'value': label} for label in
                                             data['Unfalltyp_Label'].unique()],
                                    placeholder="Wähle einen Unfalltyp aus", multi=True,
                                    style={'margin-bottom': '20px'})
dropdown_car_types = dcc.Dropdown(id='vehicle-type-filter',
                                  options=[{'label': 'Fahrrad', 'value': 'IstRad'},
                                           {'label': 'PKW', 'value': 'IstPKW'},
                                           {'label': 'Fußgänger', 'value': 'IstFuss'},
                                           {'label': 'Kraftrad', 'value': 'IstKrad'},
                                           {'label': 'Sonstiges', 'value': 'IstSonstig'}],
                                  placeholder="Wähle Fahrzeugtyp aus", multi=True, style={'margin-bottom': '20px'})
dropdown_shap_class = dcc.Dropdown(id='shap-target-dropdown',
                                   options=[{'label': f'Shap class {i}', 'value': i} for i in
                                            range(len(shap_classes))],
                                   placeholder="Select a shap value target class",
                                   style={'width': '50%', 'margin-bottom': '20px'})
dropdown_sample_index = html.Div([html.Label("Select Sample Index:", style={'font-weight': 'bold'}),
                                  dcc.Dropdown(id='sample-index-dropdown',
                                               options=[{'label': f'Sample {i}', 'value': i} for i in
                                                        range(len(data))],
                                               placeholder="Select a sample index",
                                               style={'width': '50%', 'margin-bottom': '20px'})])
dropdown_select_features = html.Div([
    html.Label("Select Features to Display:", style={'font-weight': 'bold'}),
    dcc.Dropdown(
        id="feature-dropdown",
        options=[{'label': col, 'value': col} for col in attributes],
        multi=True,
        value=attributes,  # Default selected features
        placeholder="Select features"
    ),
])
###ibrahim

# 1. Line Chart: Accidents by Hour
line_chart_accidents_per_hour = html.Div([
    html.Label("Wählen Sie die Art des Tages:"),
    dcc.Dropdown(
        id='day-type-dropdown',
        options=[ {'label': 'Feiertag', 'value': 0}, {'label': 'Werktag', 'value': 1}],
        value=1)
])
# Callback 2: Pie Chart for Accident Types by Weekday (monthly/year filter)
pie_chart_accident_types_by_day = html.Div([
    html.Label("Wählen Sie das Jahr und den Monat für Wochentagsverteilung:"),
    dcc.Dropdown(
        id='year-month-dropdown',
        options=[{'label': f"{year}-{month}", 'value': f"{year}-{month}"} for year in
                 sorted(data['Jahr'].unique())
                 for month in range(1, 13)],
        value='2019-9' #default value
    )
])


# 4: Parallel Coordinates Plot
parallel_coordinates_plot= html.Div([
    # Parallel Coordinates Plot Dropdown
    html.Div([
        html.Label("Wählen Sie die Spalten für das Parallel Coordinates Plot:"),
        dcc.Dropdown(
            id='parallel-coords-columns',
            options=[{'label': col, 'value': col} for col in data.columns],
            value=['Wahrscheinlichkeit Klasse 0',
                   'Wahrscheinlichkeit Klasse 1', 'Wahrscheinlichkeit Klasse 2','Unfallklasse Bestimmt',
                   'Unsicherheits-Score'],  # Default selected columns
            multi=True  # Allow multiple columns
        )
    ])
])

# 5. Confusion Matrix: Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
confusion_matrix_heatmap = html.Div([
    html.Div([html.Label("Confusion Matrix für Unfallklasse:")]),
])

# 6. Bar Chart: Accidents by Type per Month with Year filter
bar_chart_accidents_by_type = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown-type',
        options=[{'label': str(year),
                   'value': year}
                 for year in range(2016, 2023)],
        value=2020)])

# 7. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
pie_chart_accidents_dist = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
                id='year-dropdown-severity',
                options=[{'label': str(year),
                          'value': year}
                         for year in range(2016, 2023)],
                value=2022),
    html.Label("Wählen Sie den Monat:"),
    dcc.Dropdown(
        id='month-dropdown-severity',
        options=[{'label': str(month),
                  'value': month}
                 for month in range(1, 13)],
        value=9), ])

# 8. Bar Chart: Accidents by Vehicle Type per Month with Year filter
bar_chart_accidents_by_vehicle = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown',
        options=[
            {'label': str(year),
             'value': year}
            for year in range(2016, 2023)],
        value=2020), ],
        style={'width': '48%', 'display': 'inline-block'}
)

# 9. Pie Chart for Accident Types by Year (monthly)
pie_chart_accident_types_by_year = html.Div([
    html.Label("Wählen Sie das Jahr für Unfallarten:"),
    dcc.Dropdown(
        id='year-dropdown-monthly',
        options=[{'label': str(year),
                  'value': year} for year
               in sorted(
              data['Jahr'].unique())],
        value= sorted(data['Jahr'].unique())[0])
])

# 10. Scatter Plot: Correlation between Lighting, Road Conditions, and Accident Type (without filter)
scatter_plot_correlations = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown-speed',
        options=[{'label': str(year),
                  'value': year}
                 for year in range(2016, 2023)],
        value=2020), ],
        style={'width': '48%', 'display': 'inline-block'}
)
