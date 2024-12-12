from dash import dcc, html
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

line_chart_accidents_per_hour = html.Div(
    [html.Label("Wählen Sie die Art des Tages:"), dcc.Dropdown(id='day-type-dropdown', options=[
        {'label': 'Feiertag', 'value': 0}, {'label': 'Werktag', 'value': 1}], value=1)])
bar_chart_accidents_by_vehicle = html.Div([html.Label("Wählen Sie das Jahr:"), dcc.Dropdown(id='year-dropdown',
                                                                                            options=[
                                                                                                {'label': str(year),
                                                                                                 'value': year} for
                                                                                                year in
                                                                                                range(2016, 2023)],
                                                                                            value=2020), ],
                                          style={'width': '48%', 'display': 'inline-block'})
bar_chart_accidents_by_type = html.Div([html.Label("Wählen Sie das Jahr:"), dcc.Dropdown(id='year-dropdown-type',
                                                                                         options=[{'label': str(year),
                                                                                                   'value': year} for
                                                                                                  year in
                                                                                                  range(2016, 2023)],
                                                                                         value=2020)])
pie_chart_accidents_dist = html.Div([html.Label("Wählen Sie das Jahr:"), dcc.Dropdown(id='year-dropdown-severity',
                                                                                      options=[{'label': str(year),
                                                                                                'value': year} for
                                                                                               year in
                                                                                               range(2016, 2023)],
                                                                                      value=2020),
                                     html.Label("Wählen Sie den Monat:"), dcc.Dropdown(id='month-dropdown-severity',
                                                                                       options=[{'label': str(month),
                                                                                                 'value': month} for
                                                                                                month in range(1, 13)],
                                                                                       value=1), ])
scatter_plot_correlations = html.Div([html.Label("Wählen Sie das Jahr:"), dcc.Dropdown(id='year-dropdown-speed',
                                                                                       options=[{'label': str(year),
                                                                                                 'value': year} for
                                                                                                year in
                                                                                                range(2016, 2023)],
                                                                                       value=2020), ],
                                     style={'width': '48%', 'display': 'inline-block'})
pie_chart_accident_types_by_year = html.Div(
    [html.Label("Wählen Sie das Jahr für Unfallarten:"), dcc.Dropdown(id='year-dropdown-monthly',
                                                                      options=[{'label': str(year),
                                                                                'value': year} for year
                                                                               in sorted(
                                                                              data['Jahr'].unique())],
                                                                      value=
                                                                      sorted(data['Jahr'].unique())[0])])
pie_chart_accident_types_by_day = html.Div([
    html.Label("Wählen Sie das Jahr und den Monat für Wochentagsverteilung:"),
    dcc.Dropdown(
        id='year-month-dropdown',
        options=[{'label': f"{year}-{month}", 'value': f"{year}-{month}"} for year in
                 sorted(data['Jahr'].unique())
                 for month in range(1, 13)],
        value='2020-1'  # Default value (January 2020)
    )
])
