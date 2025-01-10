from dash import dcc, html

from src.main.python.application.data.data_loader import crash_data, FEATURES, SHAP_CLASSES

date_picker_range = dcc.DatePickerRange(id='date-range-picker', start_date=crash_data.df['Datum'].min().date(),
                                        end_date=crash_data.df['Datum'].max().date(), display_format='DD.MM.YYYY',
                                        style={'margin-bottom': '20px'})
dropdown_crash_types = dcc.Dropdown(id='unfalltyp-filter',
                                    options=[{'label': label, 'value': label} for label in
                                             crash_data.df['Unfalltyp_Label'].unique()],
                                    placeholder="Wähle einen Unfalltyp aus", multi=True,
                                    style={'margin-bottom': '20px'})
dropdown_car_types = dcc.Dropdown(id='vehicle-type-filter',
                                  options=[{'label': 'Fahrrad', 'value': 'IstRad'},
                                           {'label': 'PKW', 'value': 'IstPKW'},
                                           {'label': 'Fußgänger', 'value': 'IstFuss'},
                                           {'label': 'Kraftrad', 'value': 'IstKrad'},
                                           {'label': 'Sonstiges', 'value': 'IstSonstig'}],
                                  placeholder="Wähle Fahrzeugtyp aus", multi=True, style={'margin-bottom': '20px'})
##### SHAP waterfall
radio_items_shap_class = dcc.RadioItems(id='shap-target-radio-items',
                                        options=[{'label': f'Shap Klasse {i}', 'value': i} for i in
                                                 range(len(SHAP_CLASSES))],
                                        style={'width': '50%', 'margin-bottom': '20px'}, value=0)

dropdown_shap_sample_index = html.Div([html.Label("Datenreihe auswählen:", style={'font-weight': 'bold'}),
                                       dcc.Dropdown(id='sample-index-dropdown',
                                                    options=[{'label': f'Reihe {i}', 'value': i} for i in
                                                             range(len(crash_data.df))],
                                                    placeholder="Datenreihe auswählen",
                                                    style={'width': '50%', 'margin-bottom': '20px'}, )])

dropdown_select_features = html.Div([
    html.Label("Features auswählen:", style={'font-weight': 'bold'}),
    dcc.Dropdown(
        id="feature-dropdown",
        options=[{'label': "Alle auswählen", 'value': "all"}] + [{'label': col, 'value': col} for col in FEATURES],
        multi=True,
        value=FEATURES,  # Default selected features
        placeholder="Features auswählen"
    ),
])

# Graph for SHAP summary plot
graph_shap_summary = dcc.Graph(id="shap-summary-plot")

force_shap_graph = dcc.Graph(id='shap-force-plot')

feature_selector = dcc.Dropdown(
    id='feature-selector',
    options=[{'label': attr, 'value': attr} for attr in FEATURES],
    placeholder="Select a feature for x-axis",
    value=FEATURES[0],  # Default to the first feature
    style={'width': '50%', 'margin-bottom': '10px'}
)

interaction_selector = dcc.Dropdown(
    id='interaction-selector',
    options=[{'label': attr, 'value': attr} for attr in FEATURES],
    placeholder="Optional: Select a feature to color by",
    value=None,
    style={'width': '50%', 'margin-bottom': '10px'})



###ibrahim

# 1. Line Chart: Accidents by Hour
line_chart_accidents_per_hour = html.Div([
    html.Label("Wählen Sie die Art des Tages:"),
    dcc.Dropdown(
        id='day-type-dropdown',
        options=[{'label': 'Feiertag', 'value': 0}, {'label': 'Werktag', 'value': 1},
                 {'label': 'Werktag & Feiertag', 'value': 2}],
        value=1)
])
# Callback 2: Pie Chart for Accident Types by Weekday (monthly/year filter)
pie_chart_accident_types_by_day = html.Div([
    html.Label("Wählen Sie das Jahr und den Monat für Wochentagsverteilung:"),
    dcc.Dropdown(
        id='year-month-dropdown',
        options=[{'label': 'All', 'value': 'All'}] +
                [{'label': f"{year}-{month}", 'value': f"{year}-{month}"}
                 for year in sorted(crash_data.df['Jahr'].unique())
                 for month in range(1, 13)],
        value='2019-9'  # القيمة الافتراضية

    )
])

# 4: Parallel Coordinates Plot
parallel_coordinates_plot = html.Div([
    # Parallel Coordinates Plot Dropdown
    html.Div([
        html.Label("Wählen Sie die Spalten für das Parallel Coordinates Plot:"),
        dcc.Dropdown(
            id='parallel-coords-columns',
            options=[{'label': col, 'value': col} for col in crash_data.df.columns],
            value=['Wahrscheinlichkeit Klasse 0',
                   'Wahrscheinlichkeit Klasse 1', 'Wahrscheinlichkeit Klasse 2', 'Unfallklasse Bestimmt',
                   'Unsicherheits-Score'],  # Default selected columns
            multi=True  # Allow multiple columns
        )
    ])
])

# 5. Confusion Matrix: Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
confusion_matrix_heatmap = html.Div([
    html.Div([html.Label("Confusion Matrix für Unfallklasse Einstufung:")]),
])

# 6. Bar Chart: Accidents by Type per Month with Year filter
bar_chart_accidents_by_type = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown-type',
        options=[{'label': 'All', 'value': 'All'}] + [{'label': str(year), 'value': year} for year in
                                                      range(2016, 2023)],

        value=2020)])

# 7. Pie Chart: Distribution of Accidents by Severity with Year and Month filter.
pie_chart_accidents_dist = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown-severity',
        options=[{'label': 'All', 'value': 'All'}] + [{'label': str(year), 'value': year} for year in
                                                      range(2016, 2023)],
        value=2022,  # القيمة الافتراضية هي '2022'
        clearable=False  # يمنع إزالة الخيار المحدد
    ),
    html.Label("Wählen Sie den Monat:"),
    dcc.Dropdown(
        id='month-dropdown-severity',
        options=[{'label': 'All', 'value': 'All'}] + [{'label': str(month), 'value': month} for month in range(1, 13)],
        value=9,
        clearable=False  # يمنع إزالة الخيار المحدد
    )
])

# # 77. Pie Chart: Distribution of Accidents by Unfallklasse bestimmt
# pie_chart_accidents_dist_unfallklasse = html.Div([
#     html.Label("Wählen Sie die Unfallklasse:"),
#     dcc.Dropdown(
#         id='unfallklasse-dropdown',
#         options=[{'label': 'All', 'value': 'All'}] + [{'label': str(value), 'value': value} for value in crash_data.df['unfallklasse bestimmt'].unique()],
#         value='All',  # القيمة الافتراضية هي 'All'
#         clearable=False  # يمنع إزالة الخيار المحدد
#     ),
# ])

# # 77. Pie Chart: Distribution of Accidents by Unfallklasse bestimmt
# pie_chart_accidents_dist_unfallklasse =html.Div([
#         html.Label("Wählen Sie das Jahr für Unfallklasse bestimmt:"),
#         dcc.Dropdown(
#             id='year-dropdown-unfallklasse',
#             options=[{'label': str(year), 'value': year} for year in range(2016, 2023)],
#             value=2020  # القيمة الافتراضية هي 2020
#         ),
#     ]),


# 8. Bar Chart: Accidents by Vehicle Type per Month with Year filter
bar_chart_accidents_by_vehicle = html.Div([
    html.Label("Wählen Sie das Jahr:"),
    dcc.Dropdown(
        id='year-dropdown',
        options=[{'label': 'All Years', 'value': 'all'}] + [{'label': str(year), 'value': year} for year in
                                                            range(2016, 2023)],
        value='all'  # القيمة الافتراضية هي "all"
    )
    , ],
    style={'width': '48%', 'display': 'inline-block'}
)

# 9. Pie Chart for Accident Types by Year (monthly)
pie_chart_accident_types_by_year = html.Div([
    html.Label("Wählen Sie das Jahr für Unfallarten:"),
    dcc.Dropdown(
        id='year-dropdown-monthly',
        options=[{'label': 'All Years', 'value': 'all'}] + [{'label': str(year), 'value': year} for year in
                                                            range(2016, 2023)],
        value='all'  # القيمة الافتراضية هي "all"
    )

])

# 10. Scatter Plot: Correlation between Lighting, Road Conditions, and Accident Type.
scatter_plot_correlations = html.Div([
    html.Div([
        html.Label("Wählen Sie das Jahr:"),
        dcc.Dropdown(
            id='year-dropdown-speed',
            options=[{'label': 'All', 'value': 'all'}] + [{'label': str(year), 'value': year} for year in
                                                          range(2016, 2023)],
            value='all'  # القيمة الافتراضية هي 'All'
        ),
    ], style={'width': '48%', 'display': 'inline-block'}),

    html.Div([
        html.Label("Wählen Sie den Monat:"),
        dcc.Dropdown(
            id='month-dropdown-speed',
            options=[{'label': 'All', 'value': 'all'}] + [{'label': str(month), 'value': month} for month in
                                                          range(1, 13)],
            value='all'  # القيمة الافتراضية هي 'All'
        ),
    ], style={'width': '48%', 'display': 'inline-block', 'margin-left': '10px'})
])

# Callback 11: Bar Chart for Distribution of Accidents by Street Name with Year, Month, and Severity filters
Bar_Chart_for_Accedents = html.Div([
    html.Div([
        html.Label("Wählen Sie das Jahr:"),
        dcc.Dropdown(
            id='year-dropdown-street',
            options=[{'label': 'All', 'value': 'All'}] + [{'label': str(year), 'value': year} for year in range(2016, 2023)],
            value='All'  # القيمة الافتراضية هي "All"
        ),
        html.Label("Wählen Sie den Monat:"),
        dcc.Dropdown(
            id='month-dropdown-street',
            options=[{'label': 'All', 'value': 'All'}] + [{'label': str(month), 'value': month} for month in range(1, 13)],
            value='All'  # القيمة الافتراضية هي "All"
        ),
        html.Label("Wählen Sie den Schweregrad des Unfalls:"),
        dcc.Dropdown(
            id='severity-dropdown-street',
            options=[
                {'label': 'Unfall mit Getöteten', 'value': 0},
                {'label': 'Unfall mit Schwerverletzten', 'value': 1},
                {'label': 'Unfall mit Leichtverletzten', 'value': 2}
            ],
            value=2
        )
    ], style={'width': '48%', 'display': 'inline-block'}),
])

# Bar Chart 12: Accidents by Unfallart per Month and Year filter instead of pie chart 9
Bar_Chart_by_Unfallart = html.Div([
    html.Div([
        html.Label("Wählen Sie das Jahr:"),
        dcc.Dropdown(
            id='year-dropdown-unfallarten',
            options=[{'label': 'All', 'value': 'All'}] + [{'label': str(year), 'value': year} for year in
                                                          range(2016, 2023)],
            value='All'  # الخيار الافتراضي هو "All"
        ),
        html.Label("Wählen Sie den Monat:"),
        dcc.Dropdown(
            id='month-dropdown-unfallarten',
            options=[{'label': 'All', 'value': 'All'}] + [{'label': str(month), 'value': month} for month in
                                                          range(1, 13)],
            value='All'  # الخيار الافتراضي هو "All"
        ),
    ], style={'width': '48%', 'display': 'inline-block'})

])


