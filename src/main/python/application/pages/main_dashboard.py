import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import logging.config
import dash
from dash import html, dcc, Input, Output, State, callback
import dash_daq as daq
import dash_bootstrap_components as dbc

from src.main.python.application.data.data_loader import crash_data, UNFALLTYP_MAPPING, STRASSENART_MAPPING, \
    STRASSENVERHAELTNISSE_MAPPING, LICHTVERHAELTNISSE_MAPPING, UNFALLART_MAPPING, FEATURES, SHAP_CLASSES, \
    SHAP_FEATURES_COLOR_MAP, \
    get_shap_column_names

logger = logging.getLogger('main dashboard')
dash.register_page(__name__, path='/dashboard')

# layout = get_dashboard_layout(Page.MAIN_DASHBOARD)


df = crash_data.df

unique_months = sorted(df['Datum'].dt.to_period('M').unique())
unique_dates = [pd.Timestamp(str(month) + "-01") for month in unique_months]
slider_marks = {
    i: {
        'label': str(date.month_name()[:3]) + str(date.year),
        'style': {
            'marginTop': '45px',
            'transform': 'rotate(90deg) translateX(-50%)',
            'textAlign': 'left',
        }
    } for i, date in enumerate(unique_dates)}
initial_filters = [
    {'wahr': wahr, 'bestimmt': bestimmt}
    for wahr in [0, 1, 2]
    for bestimmt in [0, 1, 2]
]
""" Create a figure containing the map layer superimposed with the car crashes data
    Parameters are for the data filtering according to the year range (year_range)
    and the crash type (type_list)
"""

unique_stadtteile = sorted(crash_data.df['Stadtteil'].unique())
rows = html.Div(
    children=[
        dbc.Row(
            children=[dbc.Col(
                html.Div(
                    children=[
                        html.H6("Unsicherheits-Score", style={'marginBottom': '10px'}),
                        dcc.RangeSlider(
                            id='uncertainty-score-slider',
                            min=0.28,
                            max=1,
                            step=0.01,
                            value=[0.28, 1],
                            marks={0.28: '<30%', 0.4: '40%', 0.5: '50%', 0.6: '60%',
                                   0.7: '70%', 0.8: '80%', 0.9: '90%', 1: '100%'},
                            tooltip={'always_visible': False, 'placement': 'bottom'}
                        ),
                        html.H6("Tageszeit", style={'marginBottom': '10px'}),
                        dcc.RangeSlider(
                            id='daytime-range-slider',
                            min=0,
                            max=23,
                            step=1,
                            value=[0, 23],
                            marks={i: f'{str(i).zfill(2)}:00' for i in range(0, 24) if i % 2 == 0},
                            tooltip={'always_visible': False, 'placement': 'bottom'}
                        ),
                        html.H6("Max SHAP Value Contribution", style={'marginBottom': '10px'}),
                        dcc.RangeSlider(
                            id='shap-range-slider',
                            min=0,
                            max=100,
                            step=1,
                            value=[0, 100],
                            marks={
                                0: "0%",
                                25: "25%",
                                50: "50%",
                                75: "75%",
                                100: "100%"
                            },
                            tooltip={'always_visible': False, 'placement': 'bottom'}
                        ),
                    ],
                    style={'marginBottom': '20px'}
                ),
                width=5,
            ),
                dbc.Col(
                    html.Div(
                        children=[
                            html.H6("Confusion Matrix"),
                            dcc.Graph(id='interactive-confusion-matrix', config={'displayModeBar': False},
                                      style={'margin': '0 auto', 'padding': '0', 'width': '250px', 'height': '250px',
                                             'marginTop': '0px'}),
                            dcc.Store(id='confusion-matrix-filters', data={'filters': initial_filters}),
                        ],
                    ), width='auto'),
                dbc.Col(
                    html.Div(
                        children=[
                            html.H6("SHAP Ziel-Unfallklasse"),
                            dcc.RadioItems(id='shap-target-radio-items',
                                           options=[{'label': 'Unfallklasse 0 (getötet)', 'value': 0},
                                                    {'label': 'Unfallklasse 1 (schwerverletzt)', 'value': 1},
                                                    {'label': 'Unfallklasse 2 (leichtverletzt)', 'value': 2}],
                                           style={'width': '50%', 'marginTop': '20px', 'marginBottom': '20px'},
                                           value=0),
                            html.H6("Markiere Klasse Wahr / Bestimmt"),
                            daq.ToggleSwitch(
                                id='unfallklasse-toggle',
                                label=['Actual (Wahr)', 'Predicted (Bestimmt)'],  # Toggle labels
                                value=False,  # Default to "Unfallklasse Wahr"
                                style={'width': '50%', 'marginTop': '20px', 'marginStart': '10px'}
                            )
                        ]
                    )
                ),
                dbc.Col(
                    html.Div(
                        children=[
                            html.H6("Stadtteile: Lasso-Presets"),
                            dcc.Dropdown(
                                id='stadtteile-preset-dropdown',
                                options=[{'label': stadtteil, 'value': stadtteil} for stadtteil in unique_stadtteile],
                                value=unique_stadtteile,
                                placeholder="Select a Stadtteil preset",
                                multi=True,
                                style={'maxHeight': '200px', 'overflowY': 'auto', 'width': '300px'},
                            )
                        ]
                    )
                )
            ],
            style={'marginBottom': '-40px'}
        ),

        # Row for the map and crash types filter
        dbc.Row(
            dbc.Col(
                html.Div(
                    children=[
                        dcc.Graph(id='mapbox', config={'scrollZoom': True}),  # Map
                        # Button to open/close the filter

                        dbc.Col(
                            html.Div(
                                [
                                    dbc.Button("🝖 Filter", id="open-offcanvas-filter", n_clicks=0,
                                               style={"margin": "5px"}),
                                    dbc.Button("🛈 Legende", id="open-offcanvas-legend", n_clicks=0,
                                               style={"margin": "5px"}),
                                    dbc.Button("▶⏸ Play/Pause", id="play-button", n_clicks=0, style={"margin": "5px"}),
                                    dcc.Location(id="page-reloader", refresh=True),
                                    dbc.Button(
                                        "↺ Reset Filter", id="reset-filters-button", n_clicks=0, style={"margin": "5px"}
                                    ),
                                ],
                                style={"marginLeft": "10px", "marginBottom": "10px"}
                                # Align below and to the left of the map
                            ),
                            width="auto"
                        ),

                        dcc.Interval(
                            id='interval-update',
                            interval=1000,  # Update every second (adjust for desired speed)
                            n_intervals=0,
                            disabled=True
                        ),

                        dbc.Offcanvas(
                            html.Div(
                                children=[
                                    html.Hr(),
                                    dbc.Checkbox(id='checkbox-crashtypes', label=html.H5("Unfalltypen"),
                                                 style={"font-size": "16px"}, value=True),
                                    dbc.Checklist(
                                        crash_data.crashtype_list,
                                        crash_data.crashtype_list,
                                        id='crashtype-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.Hr(),
                                    dbc.Checkbox(id='checkbox-crashkind', label=html.H5("Unfallarten"),
                                                 style={"font-size": "16px"}, value=True),
                                    dbc.Checklist(
                                        crash_data.crashkind_list,
                                        crash_data.crashkind_list,
                                        id='crashkind-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.Hr(),
                                    dbc.Checkbox(id='checkbox-streetconditions', label=html.H5("Straßenverhältnisse"),
                                                 style={"font-size": "16px"}, value=True),
                                    dbc.Checklist(
                                        crash_data.streetconditions_list,
                                        crash_data.streetconditions_list,
                                        id='streetconditions-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.Hr(),
                                    dbc.Checkbox(id='checkbox-lightconditions', label=html.H5("Lichtverhältnisse"),
                                                 style={"font-size": "16px"}, value=True),
                                    dbc.Checklist(
                                        crash_data.lightconditions_list,
                                        crash_data.lightconditions_list,
                                        id='lightconditions-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.Hr(),
                                    dbc.Checkbox(id='checkbox-streetkind', label=html.H5("Strassenarten"),
                                                 style={"font-size": "16px"}, value=True),
                                    dbc.Checklist(
                                        crash_data.streettype_list,
                                        crash_data.streettype_list,
                                        id='streettype-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    )
                                ]
                            ),
                            id="offcanvas-filters",
                            title="Filter",
                            is_open=False,
                            style={"width": "300px"}  # Set the width of the sidebar
                        ),

                        dbc.Offcanvas(
                            html.Div(
                                children=[
                                    html.H5("Unfalltypen"),
                                    html.Ul(
                                        children=[html.Li(f'{k}: {v}') for k, v in UNFALLTYP_MAPPING.items()],
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Unfallarten"),
                                    html.Ul(
                                        children=[html.Li(f'{k}: {v}') for k, v in UNFALLART_MAPPING.items()],
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Lichtverhältnisse"),
                                    html.Ul(
                                        children=[html.Li(f'{k}: {v}') for k, v in LICHTVERHAELTNISSE_MAPPING.items()],
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Straßenverhältnisse"),
                                    html.Ul(
                                        children=[html.Li(f'{k}: {v}') for k, v in
                                                  STRASSENVERHAELTNISSE_MAPPING.items()],
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Straßenarten"),
                                    html.Ul(
                                        children=[html.Li(f'{k}: {v}') for k, v in STRASSENART_MAPPING.items()],
                                        style={"marginBottom": "20px"}
                                    ),
                                ]
                            ),
                            id="offcanvas-legend",
                            title="Legende",
                            is_open=False,
                            style={"width": "300px"}  # Set the width of the sidebar
                        )

                    ],
                    style={"position": "relative"}  # To position the filter button over the map
                ),
                width=12  # Full width for the map
            )
        ),
        # Row for the slider (aligned below the map)
        dbc.Row(
            dbc.Col(
                html.Div(
                    children=[
                        html.H6(children='Zeitachse', style={'marginBottom': '10px'}),
                        dcc.RangeSlider(
                            id='month-range-slider',
                            min=0,
                            max=len(unique_dates) - 1,
                            step=1,
                            value=[0, len(unique_dates) - 1],
                            marks=slider_marks,
                            tooltip={'always_visible': False, 'placement': 'bottom'}
                        ),
                    ],
                    # style={'marginTop': '20px', 'paddingLeft': '10px', 'paddingRight': '20px'}
                ),
                width=12,  # Slider spans full width
            )
        ),

        # Row for SHAP Waterfall plot
        dbc.Row(
            dbc.Col(
                html.Div([
                    dcc.Graph(
                        id='shap-waterfall-plot',
                        config={'displayModeBar': False},
                        style={'height': '400px', 'marginTop': '50px'}
                    ),
                    dcc.Dropdown(
                        id="shap-features-dropdown",
                        options=[{'label': "Alle auswählen", 'value': "all"}] + [{'label': col, 'value': col} for col in
                                                                                 FEATURES],
                        multi=True,
                        value=FEATURES,  # Default selected features
                        placeholder="Features auswählen"
                    ),
                    dcc.Graph(
                        id='average-shap-waterfall-plot',
                        config={'displayModeBar': False},
                        style={'height': '400px', 'marginTop': '50px'}
                    ),
                ]),
                width=12  # Full-width for SHAP plot
            )
        ),
    ],
    style={'marginBottom': '0px'}
)
layout = dbc.Container(rows, fluid=True)

""" Create the layout of the web-based dashboard using dash bootstrap components and dash core components"""


@callback(
    Output('mapbox', 'figure'),
    [
        Input('month-range-slider', 'value'),
        Input('crashtype-check-list', 'value'),
        Input('crashkind-check-list', 'value'),
        Input('lightconditions-check-list', 'value'),
        Input('streetconditions-check-list', 'value'),
        Input('streettype-check-list', 'value'),
        Input('uncertainty-score-slider', 'value'),
        Input('daytime-range-slider', 'value'),
        Input('confusion-matrix-filters', 'data'),
        Input('shap-target-radio-items', 'value'),
        Input('shap-range-slider', 'value'),
        Input('unfallklasse-toggle', 'value'),
        Input('stadtteile-preset-dropdown', 'value'),  # Add Stadtteile preset input
        Input('mapbox', 'selectedData'),  # Manual lasso selection
    ]
)
def plot_crash_location(date_range, crashtype_list, crashkind_list, light_conditions_list, street_conditions_list,
                        streettype_list, uncertainty_range, daytime_range, confusion_matrix_store, shap_target_class,
                        shap_percentage_range, toggle_value, selected_stadtteile, lasso_selection):
    selected_toggle_class = 'Unfallklasse Bestimmt' if toggle_value else 'Unfallklasse Wahr'
    # Step 1: Apply filters
    filtered_df = apply_filter_on_df(
        confusion_matrix_store, crashkind_list, crashtype_list, date_range,
        daytime_range, light_conditions_list, street_conditions_list,
        streettype_list, uncertainty_range, selected_stadtteile, lasso_selection
    )

    # Step 2: Calculate SHAP-specific data for the selected class
    shap_columns = [col for col in crash_data.df.columns if col.startswith(f"SHAP_{shap_target_class}_")]
    if filtered_df.empty or not shap_columns:
        # Handle empty filtered_df or missing SHAP columns
        fig = go.Figure()
        fig.add_annotation(
            text="No crashes found for the selected filters.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="red")
        )
        fig.update_layout(
            mapbox_style="carto-positron",
            mapbox=dict(center={'lat': crash_data.center_lat, 'lon': crash_data.center_long}, zoom=10),
            margin={"r": 0, "l": 0, "b": 0, "t": 30}
        )
        return fig

    filtered_df['Most_Impactful_Feature'] = filtered_df[shap_columns].abs().idxmax(axis=1)
    filtered_df['Most_Impactful_Feature'] = filtered_df['Most_Impactful_Feature'].str.replace(
        f"SHAP_{shap_target_class}_", ""
    )

    # Step 3: Extract corresponding SHAP value and percentage
    most_impactful_shap_columns = filtered_df['Most_Impactful_Feature'].apply(
        lambda feature: f"SHAP_{shap_target_class}_{feature}"
    )
    filtered_df['Max_SHAP_Value'] = [
        filtered_df.at[idx, col] for idx, col in zip(filtered_df.index, most_impactful_shap_columns)
    ]
    filtered_df['SHAP_Abs_Sum'] = filtered_df[shap_columns].abs().sum(axis=1)
    filtered_df['Max_SHAP_Percentage'] = (filtered_df['Max_SHAP_Value'].abs() / filtered_df['SHAP_Abs_Sum']) * 100

    # Step 4: Filter data by SHAP percentage range from the slider
    filtered_df = filtered_df[
        (filtered_df['Max_SHAP_Percentage'] >= shap_percentage_range[0]) &
        (filtered_df['Max_SHAP_Percentage'] <= shap_percentage_range[1])
        ]
    if filtered_df.empty:
        # Handle case when filtering leaves no data
        fig = go.Figure()
        fig.add_annotation(
            text="No crashes found for the selected range.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="red")
        )
        fig.update_layout(
            mapbox_style="carto-positron",
            mapbox=dict(center={'lat': crash_data.center_lat, 'lon': crash_data.center_long}, zoom=10),
            margin={"r": 0, "l": 0, "b": 0, "t": 30}
        )
        return fig

    # Step 5: Ensure SHAP values for marker size are positive
    filtered_df['Marker_Size'] = filtered_df['Max_SHAP_Value'].abs()

    # Optional: Normalize sizes for better visualization
    max_marker_size = 20  # Maximum size of the marker
    min_marker_size = 5  # Minimum size of the marker
    # filtered_df['Marker_Size'] = (((filtered_df['Marker_Size'] - filtered_df['Marker_Size'].min())
    #                                / (filtered_df['Marker_Size'].max() - filtered_df['Marker_Size'].min()))
    #                               * (max_marker_size - min_marker_size) + min_marker_size)

    filtered_df['Marker_Size'] = filtered_df['Max_SHAP_Percentage'] * .13  # scale down [0, 100] range

    # Step 6: Build the map figure
    fig = px.scatter_mapbox(
        filtered_df,
        lat='Latitude',
        lon='Longitude',
        zoom=11,
        height=600,
        title=None,
        opacity=.7,
        center={'lat': crash_data.center_lat, 'lon': crash_data.center_long},
        mapbox_style="carto-positron",
        size_max=13,
        text=filtered_df[selected_toggle_class].astype(str),
        hover_data={
            'Datum': True,
            'Unsicherheits-Score': True,
            'Max_SHAP_Value': True,
            'Max_SHAP_Percentage': True,
            'Unfalltyp_Label': True,
            'Unfallart_Label': True,
            'Lichtverhältnisse_Label': True,
            'Straßenverhältnisse_Label': True,
            'Straßenart_Label': True,
            'Marker_Size': False,
            'Latitude': False,
            'Longitude': False
        },
        color='Most_Impactful_Feature',
        size='Marker_Size',
        color_discrete_map=SHAP_FEATURES_COLOR_MAP,
        category_orders={"Most_Impactful_Feature": FEATURES},  # Fixed order
    )

    # Modify hovertemplate to avoid displaying unwanted fields
    fig.update_traces(
        hovertemplate=(
            "Datum: %{customdata[0]}<br>"
            "Unsicherheits-Score: %{customdata[1]}<br>"
            "Max SHAP Value: %{customdata[2]}<br>"
            "Max SHAP Percentage: %{customdata[3]}<br>"
            "Unfalltyp: %{customdata[4]}<br>"
            "Unfallart: %{customdata[5]}<br>"
            "Lichtverhältnisse: %{customdata[6]}<br>"
            "Straßenverhältnisse: %{customdata[7]}<br>"
            "Straßenart: %{customdata[8]}<extra></extra>"
        ),
        customdata=filtered_df[
            [
                'Datum', 'Unsicherheits-Score', 'Max_SHAP_Value', 'Max_SHAP_Percentage',
                'Unfalltyp_Label', 'Unfallart_Label', 'Lichtverhältnisse_Label',
                'Straßenverhältnisse_Label', 'Straßenart_Label'
            ]
        ].values
    )

    fig.update_layout(margin={"r": 0, "l": 0, "b": 20},
                      legend_title=dict(text="Feature mit höchstem Einfluss (SHAP)"),  # Custom legend title
                      uirevision='unchanged'  # Ensure the figure is not reset on update
                      )
    # fig['layout']['uirevision'] = 'unchanged'

    return fig


def apply_filter_on_df(confusion_matrix_store, crashkind_list, crashtype_list, date_range, daytime_range,
                       light_conditions_list, street_conditions_list, streettype_list, uncertainty_range,
                       selected_stadtteile, lasso_selection):
    start_date, end_date = unique_dates[date_range[0]], unique_dates[date_range[1]]
    min_uncertainty, max_uncertainty = uncertainty_range

    # Confusion matrix filter
    active_confusion_matrix_filters = confusion_matrix_store.get('filters', [])
    confusion_filter = pd.Series([False] * len(df))
    for af in active_confusion_matrix_filters:
        confusion_filter |= (
                (df['Unfallklasse Wahr'] == af['wahr']) &
                (df['Unfallklasse Bestimmt'] == af['bestimmt'])
        )

    # Filter data based on other criteria
    filtered_df = df[
        (df['Unfalltyp_Label'].isin(crashtype_list))
        & (df['Unfallart_Label'].isin(crashkind_list))
        & (df['Straßenverhältnisse_Label'].isin(street_conditions_list))
        & (df['Lichtverhältnisse_Label'].isin(light_conditions_list))
        & (df['Straßenart_Label'].isin(streettype_list))
        & (df['Stadtteil'].isin(selected_stadtteile))
        & (df['Datum'] >= start_date)
        & (df['Datum'] <= end_date)
        & (df['Unsicherheits-Score'] >= min_uncertainty)
        & (df['Unsicherheits-Score'] <= max_uncertainty)
        & (df['Stunde'] >= daytime_range[0])
        & (df['Stunde'] <= daytime_range[1])
        & confusion_filter
        ]

    # Handle lasso selection
    if lasso_selection and 'points' in lasso_selection:
        selected_points = {
            (point['lat'], point['lon']) for point in lasso_selection['points']
        }
        filtered_df = filtered_df[
            filtered_df.apply(lambda row: (row['Latitude'], row['Longitude']) in selected_points, axis=1)
        ]

    return filtered_df.copy()


# Callback for toggling the offcanvas
@callback(
    Output("offcanvas-filters", "is_open"),
    [Input("open-offcanvas-filter", "n_clicks")],
    [State("offcanvas-filters", "is_open")]
)
def toggle_offcanvas_filter(n_clicks, is_open):
    # If the button is clicked and the offcanvas state changes
    if n_clicks:
        return not is_open
    return is_open


@callback(
    Output("offcanvas-legend", "is_open"),
    [Input("open-offcanvas-legend", "n_clicks")],
    [State("offcanvas-legend", "is_open")]
)
def toggle_offcanvas_legend(n_clicks, is_open):
    # If the button is clicked and the offcanvas state changes
    if n_clicks:
        return not is_open
    return is_open


@callback(
    Output("month-range-slider", "value"),
    Input('interval-update', 'n_intervals'),
    State('month-range-slider', 'value'),
    prevent_initial_call=True,
)
def update_slider(n_intervals, current_value):
    start_idx, end_idx = current_value
    end_idx = end_idx + 1

    # Reset to start or increment end_idx
    if end_idx >= len(unique_dates):
        # Optionally loop back or stop
        end_idx = 0
    return [start_idx, end_idx]


@callback(
    Output("interval-update", "disabled"),
    Input("play-button", "n_clicks"),
    State("interval-update", "disabled"),
)
def toggle(n, playing):
    if n:
        return not playing
    return playing


@callback(
    [Output('interactive-confusion-matrix', 'figure'),
     Output('confusion-matrix-filters', 'data')],
    [
        Input('month-range-slider', 'value'),
        Input('uncertainty-score-slider', 'value'),
        Input('daytime-range-slider', 'value'),
        Input('crashtype-check-list', 'value'),
        Input('crashkind-check-list', 'value'),
        Input('lightconditions-check-list', 'value'),
        Input('streetconditions-check-list', 'value'),
        Input('streettype-check-list', 'value'),
        Input('interactive-confusion-matrix', 'clickData'),
        Input('stadtteile-preset-dropdown', 'value'),
        Input('mapbox', 'selectedData')
    ],
    [State('confusion-matrix-filters', 'data')]
)
def update_confusion_matrix(date_range,
                            uncertainty_range, daytime_range, crashtype_list, crashkind_list,
                            light_conditions_list, street_conditions_list, streettype_list, click_data,
                            selected_stadtteile, lasso_selection, filter_store):
    active_filters = filter_store.get('filters', [])
    if not active_filters:
        active_filters = [
            {'wahr': wahr, 'bestimmt': bestimmt}
            for wahr in [0, 1, 2]  # All values for Unfallklasse Wahr
            for bestimmt in [0, 1, 2]  # All values for Unfallklasse Bestimmt
        ]

    # Process click data for toggle functionality
    if click_data:
        x, y = click_data['points'][0]['x'], click_data['points'][0]['y']
        selected_filter = {'wahr': int(y), 'bestimmt': int(x)}
        if selected_filter in active_filters:
            active_filters.remove(selected_filter)  # Unselect
        else:
            active_filters.append(selected_filter)  # Select

    # Apply active filters and generate filtered DataFrame
    filtered_df = apply_filter_on_df(
        {'filters': active_filters},
        crashkind_list, crashtype_list, date_range, daytime_range,
        light_conditions_list, street_conditions_list, streettype_list,
        uncertainty_range, selected_stadtteile, lasso_selection
    )

    # Generate the confusion matrix
    confusion_matrix = pd.crosstab(
        filtered_df['Unfallklasse Wahr'],
        filtered_df['Unfallklasse Bestimmt']
    )

    # Force confusion matrix to always remain 3x3
    full_index = [0, 1, 2]  # Wahr categories
    full_columns = [0, 1, 2]  # Bestimmt categories
    confusion_matrix = confusion_matrix.reindex(index=full_index, columns=full_columns, fill_value=0)

    # Create a mask for active filters
    mask = pd.DataFrame(False, index=full_index, columns=full_columns)
    for af in active_filters:
        mask.loc[af['wahr'], af['bestimmt']] = True

    # Adjust color and visibility of unselected cells
    visible_data = confusion_matrix.where(mask, other=0)  # Unselected cells become "0" but retain layout
    hover_text = confusion_matrix.values  # Retain text for display in all cells

    # Build the Plotly heatmap figure
    fig = px.imshow(
        visible_data,
        labels=dict(x="Unfallklasse Bestimmt", y="Unfallklasse Wahr", color="Anzahl"),
        title="Confusion Matrix",
        color_continuous_scale="Blues",
        text_auto=True,  # Ensure numbers are displayed inside cells
        zmin=0, zmax=confusion_matrix.values.max()  # Scale between 0 and the max value
    )

    # Apply hover text for all cells
    fig.update_traces(
        text=hover_text,
        texttemplate="%{text}",
        hovertemplate="<b>Anzahl</b>: %{z}<br>"
                      "<b>Wahr</b>: %{y}<br>"
                      "<b>Bestimmt</b>: %{x}<extra></extra>",
        showscale=True
    )

    # Add layout adjustments for a consistent matrix size
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        autosize=False,
        width=220,
        height=220,
        xaxis=dict(
            title="Bestimmt",
            tickvals=full_columns,
            ticktext=["0", "1", "2"],
            zeroline=False, tickfont=dict(size=8), titlefont=dict(size=11),
            fixedrange=True
        ),
        yaxis=dict(
            title="Wahr",
            tickvals=full_index,
            ticktext=["0", "1", "2"],
            zeroline=False, tickfont=dict(size=8), titlefont=dict(size=11),
            fixedrange=True
        ),
        coloraxis_colorbar=dict(
            len=0.7,  # Shorten color bar to fit matrix
            thickness=10  # Set color bar width
        )
    )

    # Return the updated figure and active filter state
    return fig, {'filters': active_filters}


@callback(
    Output('shap-waterfall-plot', 'figure'),
    Input('mapbox', 'clickData'),
    Input('shap-target-radio-items', 'value'),
    Input('shap-features-dropdown', 'value'),

    prevent_initial_call=True
)
def update_shap_waterfall(crash_clicked_data, target_class, selected_features):
    """
    Update the SHAP waterfall plot based on the clicked crash location and selected filters.
    """
    if crash_clicked_data is None:
        return go.Figure()  # Empty figure by default

    # Extract latitude and longitude from click data
    lat, lon = crash_clicked_data['points'][0]['lat'], crash_clicked_data['points'][0]['lon']

    # Robust selection of row by latitude and longitude
    row = crash_data.df[np.isclose(crash_data.df['Latitude'], lat) & np.isclose(crash_data.df['Longitude'], lon)]

    if row.empty:
        raise ValueError(f"No matching row found for crash location: Latitude={lat}, Longitude={lon}")

    row = row.iloc[0]  # Extract the single matching row as a Series

    names_with_base = get_shap_column_names(data=crash_data.df, shap_class=target_class, include_base=True)
    shap_columns = [f"SHAP_{target_class}_{col}" for col in selected_features if
                    f"SHAP_{target_class}_{col}" in names_with_base]

    # Base value and SHAP values
    base_value = row[f"Base-Value Klasse {target_class}"]
    target_shap_values = row[shap_columns].values  # Extract SHAP values as an array
    cumulative_values = [base_value]

    # Start creating the figure
    fig = go.Figure()

    # Add waterfall bars (rectangle and triangle shapes)
    for i, (shap_value, feature) in enumerate(zip(target_shap_values, selected_features)):
        base = cumulative_values[i]  # Cumulative base before current SHAP value
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        bar_width = 0.48  # Width of rectangle

        # Rectangle (base of the house)
        fig.add_trace(go.Scatter(
            x=[i - bar_width, i + bar_width, i + bar_width, i - bar_width, i - bar_width],
            y=[min(base, end), min(base, end), max(base, end), max(base, end), min(base, end)],
            fill="toself",
            fillcolor=color,
            line=dict(color=color),
            mode="lines",
            showlegend=False
        ))

        # Triangle (roof of the house)
        fig.add_trace(go.Scatter(
            x=[i - bar_width, i, i + bar_width],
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

        cumulative_values.append(cumulative_values[-1] + shap_value)

    # Add text labels showing cumulative values and increments
    text_labels = [f"{cumulative_values[j]:.2f} ({cumulative_values[j] - cumulative_values[j - 1]:+.2f})"
                   for j in range(1, len(cumulative_values))]

    # Cumulative value points as text annotations
    fig.add_trace(go.Scatter(
        x=list(range(len(target_shap_values))),
        y=cumulative_values[:-1],  # All cumulative values except the last
        mode="markers+text",
        text=text_labels,
        textposition="top center",
        textfont={'shadow': 'auto'},
        marker=dict(size=1, color='rgba(0,0,0,0)'),  # Invisible markers
        showlegend=False
    ))

    # Finalize figure layout
    fig.update_layout(
        title=f"SHAP Waterfall Plot: Crash at Lat={lat}, Lon={lon}",
        xaxis=dict(
            title="Features",
            tickvals=list(range(len(selected_features))),
            ticktext=selected_features
        ),
        yaxis=dict(title="SHAP-Value Contribution zur Prediction"),
        margin=dict(t=30, l=20, r=20, b=20),
        showlegend=False,
    )

    return fig


@callback(
    Output('average-shap-waterfall-plot', 'figure'),
    Input('month-range-slider', 'value'),
    Input('crashtype-check-list', 'value'),
    Input('crashkind-check-list', 'value'),
    Input('lightconditions-check-list', 'value'),
    Input('streetconditions-check-list', 'value'),
    Input('streettype-check-list', 'value'),
    Input('uncertainty-score-slider', 'value'),
    Input('daytime-range-slider', 'value'),
    Input('confusion-matrix-filters', 'data'),
    Input('shap-target-radio-items', 'value'),
    Input('shap-range-slider', 'value'),
    Input('shap-features-dropdown', 'value'),
    Input('stadtteile-preset-dropdown', 'value'),
    Input('mapbox', 'selectedData')
)
def update_average_shap_waterfall(date_range, crashtype_list, crashkind_list, light_conditions_list,
                                  street_conditions_list, streettype_list, uncertainty_range, daytime_range,
                                  confusion_matrix_store, target_class, shap_percentage_range, selected_features,
                                  selected_stadtteile, lasso_selection
                                  ):
    """
    Generate a SHAP waterfall plot based on the average SHAP values for the selected target class.
    """
    # Apply filters to the dataset
    filtered_df = apply_filter_on_df(
        confusion_matrix_store, crashkind_list, crashtype_list, date_range,
        daytime_range, light_conditions_list, street_conditions_list,
        streettype_list, uncertainty_range, selected_stadtteile, lasso_selection
    )

    shap_columns = [col for col in crash_data.df.columns if col.startswith(f"SHAP_{target_class}_")]

    filtered_df['Most_Impactful_Feature'] = filtered_df[shap_columns].abs().idxmax(axis=1)
    filtered_df['Most_Impactful_Feature'] = filtered_df['Most_Impactful_Feature'].str.replace(
        f"SHAP_{target_class}_", ""
    )

    # Step 3: Extract corresponding SHAP value and percentage
    most_impactful_shap_columns = filtered_df['Most_Impactful_Feature'].apply(
        lambda feature: f"SHAP_{target_class}_{feature}"
    )
    filtered_df['Max_SHAP_Value'] = [
        filtered_df.at[idx, col] for idx, col in zip(filtered_df.index, most_impactful_shap_columns)
    ]
    filtered_df['SHAP_Abs_Sum'] = filtered_df[shap_columns].abs().sum(axis=1)
    filtered_df['Max_SHAP_Percentage'] = (filtered_df['Max_SHAP_Value'].abs() / filtered_df['SHAP_Abs_Sum']) * 100

    filtered_df = filtered_df[
        (filtered_df['Max_SHAP_Percentage'] >= shap_percentage_range[0]) &
        (filtered_df['Max_SHAP_Percentage'] <= shap_percentage_range[1])
        ]

    # Determine SHAP columns for the selected target class
    if filtered_df.empty or not shap_columns or not selected_features:
        # Handle empty filtered_df or missing SHAP columns
        fig = go.Figure()
        fig.add_annotation(
            text="No data available for the selected filters.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="red")
        )
        return fig

    # Filter the SHAP columns by the selected features
    selected_shap_columns = [f"SHAP_{target_class}_{feature}" for feature in selected_features if
                             f"SHAP_{target_class}_{feature}" in shap_columns]

    # Compute the average SHAP values and the average base value
    avg_shap_values = filtered_df[selected_shap_columns].mean()
    avg_base_value = filtered_df[f"Base-Value Klasse {target_class}"].mean()

    # Calculate cumulative values for the waterfall plot
    cumulative_values = [avg_base_value]
    for shap_value in avg_shap_values:
        cumulative_values.append(cumulative_values[-1] + shap_value)

    # Initialize the figure
    fig = go.Figure()

    # Add waterfall bars (rectangle and triangle shapes)
    for i, (shap_value, feature) in enumerate(zip(avg_shap_values, selected_features)):
        base = cumulative_values[i]  # Cumulative base before current SHAP value
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        bar_width = 0.48  # Width of rectangle

        # Rectangle (base of the house)
        fig.add_trace(go.Scatter(
            x=[i - bar_width, i + bar_width, i + bar_width, i - bar_width, i - bar_width],
            y=[min(base, end), min(base, end), max(base, end), max(base, end), min(base, end)],
            fill="toself",
            fillcolor=color,
            line=dict(color=color),
            mode="lines",
            showlegend=False
        ))

        # Triangle (roof of the house)
        fig.add_trace(go.Scatter(
            x=[i - bar_width, i, i + bar_width],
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

    # Add cumulative values as text annotations
    text_labels = [f"{cumulative_values[j]:.2f} ({cumulative_values[j] - cumulative_values[j - 1]:+.2f})"
                   for j in range(1, len(cumulative_values))]

    fig.add_trace(go.Scatter(
        x=list(range(len(avg_shap_values))),
        y=cumulative_values[:-1],  # All cumulative values except the last
        mode="markers+text",
        text=text_labels,
        textfont={'shadow': 'auto'},
        textposition="top center",
        marker=dict(size=1, color='rgba(0,0,0,0)'),  # Invisible markers
        showlegend=False
    ))

    # Finalize figure layout
    fig.update_layout(
        title=f"Durchschnitts-SHAP Waterfall Plot für Unfallklasse {target_class}",
        xaxis=dict(
            title="Features",
            tickvals=list(range(len(selected_features))),
            ticktext=selected_features
        ),
        yaxis=dict(
            title="Durchschnittl. SHAP Verteilung",
            titlefont=dict(size=11)
        ),
        margin=dict(t=30, l=20, r=20, b=20),
        showlegend=False,
    )

    return fig


@callback(
    [
        Output('shap-range-slider', 'min'),
        Output('shap-range-slider', 'max'),
        Output('shap-range-slider', 'value'),
        Output('shap-range-slider', 'marks')
    ],
    [
        Input('shap-target-radio-items', 'value'),
        Input('month-range-slider', 'value'),
        Input('crashtype-check-list', 'value'),
        Input('crashkind-check-list', 'value'),
        Input('lightconditions-check-list', 'value'),
        Input('streetconditions-check-list', 'value'),
        Input('streettype-check-list', 'value'),
        Input('uncertainty-score-slider', 'value'),
        Input('daytime-range-slider', 'value'),
        Input('confusion-matrix-filters', 'data'),
        Input('stadtteile-preset-dropdown', 'value'),  # Add Stadtteile preset input
        Input('mapbox', 'selectedData'),  # Manual lasso selection
    ]
)
def update_shap_slider(shap_target_class, date_range, crashtype_list, crashkind_list, light_conditions_list,
                       street_conditions_list, streettype_list, uncertainty_range, daytime_range,
                       confusion_matrix_store, selected_stadtteile, lasso_selection):
    # Filter the dataset based on the current filters
    filtered_df = apply_filter_on_df(
        confusion_matrix_store, crashkind_list, crashtype_list, date_range,
        daytime_range, light_conditions_list, street_conditions_list,
        streettype_list, uncertainty_range, selected_stadtteile, lasso_selection
    )

    # Calculate SHAP-specific data for the selected class
    shap_columns = [col for col in crash_data.df.columns if col.startswith(f"SHAP_{shap_target_class}_")]
    filtered_df['Most_Impactful_Feature'] = filtered_df[shap_columns].abs().idxmax(axis=1)
    filtered_df['Most_Impactful_Feature'] = filtered_df['Most_Impactful_Feature'].str.replace(
        f"SHAP_{shap_target_class}_", "")
    most_impactful_shap_columns = filtered_df['Most_Impactful_Feature'].apply(lambda x: f"SHAP_{shap_target_class}_{x}")
    filtered_df['Max_SHAP_Value'] = [
        filtered_df.at[idx, col] for idx, col in zip(filtered_df.index, most_impactful_shap_columns)
    ]
    filtered_df['SHAP_Abs_Sum'] = filtered_df[shap_columns].abs().sum(axis=1)
    filtered_df['Max_SHAP_Percentage'] = (
                                                 filtered_df['Max_SHAP_Value'].abs() / filtered_df['SHAP_Abs_Sum']
                                         ) * 100

    # Determine min and max SHAP percentages
    if filtered_df.empty:
        return 0, 100, [0, 100], {}  # Return default values for an empty dataset

    min_percentage = filtered_df['Max_SHAP_Percentage'].min()
    max_percentage = filtered_df['Max_SHAP_Percentage'].max()

    # Create marks for the slider
    marks = {
        int(min_percentage): f"{int(min_percentage)}%",
        int(max_percentage): f"{int(max_percentage)}%"
    }
    for mid_point in range(int(min_percentage) + 10, int(max_percentage), 10):
        if abs(mid_point - max_percentage) >= 5:
            marks[mid_point] = f"{mid_point}%"

    if min_percentage > max_percentage:
        min_percentage, max_percentage = max_percentage, min_percentage
    # Default the slider to the full range
    return min_percentage, max_percentage, [min_percentage, max_percentage], marks


@callback(
    Output('crashtype-check-list', 'value'),  # Update selected values in checklist
    Input('checkbox-crashtypes', 'value'),  # Listen to checkbox state
    State('crashtype-check-list', 'options')  # Access all checklist options
)
def toggle_crashtypes_checkbox(checked, options):
    if checked:
        # When the checkbox is checked, enable all items
        return options
    else:
        # When the checkbox is unchecked, deselect all items
        return []


# Toggle callback for Unfallarten
@callback(
    Output('crashkind-check-list', 'value'),  # Update selected values in checklist
    Input('checkbox-crashkind', 'value'),  # Listen to checkbox state
    State('crashkind-check-list', 'options')  # Access all checklist options
)
def toggle_crashkind_checkbox(checked, options):
    if checked:
        # When the checkbox is checked, enable all items
        return options
    else:
        # When the checkbox is unchecked, deselect all items
        return []


# Toggle callback for Straßenverhältnisse
@callback(
    Output('streetconditions-check-list', 'value'),  # Update selected values in checklist
    Input('checkbox-streetconditions', 'value'),  # Listen to checkbox state
    State('streetconditions-check-list', 'options')  # Access all checklist options
)
def toggle_streetconditions_checkbox(checked, options):
    if checked:
        # When the checkbox is checked, enable all items
        return options
    else:
        # When the checkbox is unchecked, deselect all items
        return []


# Toggle callback for Lichtverhältnisse
@callback(
    Output('lightconditions-check-list', 'value'),  # Update selected values in checklist
    Input('checkbox-lightconditions', 'value'),  # Listen to checkbox state
    State('lightconditions-check-list', 'options')  # Access all checklist options
)
def toggle_lightconditions_checkbox(checked, options):
    if checked:
        # When the checkbox is checked, enable all items
        return options
    else:
        # When the checkbox is unchecked, deselect all items
        return []


# Toggle callback for Straßenarten
@callback(
    Output('streettype-check-list', 'value'),  # Update selected values in checklist
    Input('checkbox-streetkind', 'value'),  # Listen to checkbox state
    State('streettype-check-list', 'options')  # Access all checklist options
)
def toggle_streetkind_checkbox(checked, options):
    if checked:
        # When the checkbox is checked, enable all items
        return options
    else:
        # When the checkbox is unchecked, deselect all items
        return []


@callback(
    Output('mapbox', 'selectedData'),
    [Input('stadtteile-preset-dropdown', 'value')],
)
def update_lasso_preset(selected_stadtteile):
    """
    Generate a lasso preset based on the selected Stadtteile.
    """
    if not selected_stadtteile:
        return None  # No preset applied

    # Filter dataframe for the selected Stadtteile
    filtered_df = crash_data.df[crash_data.df['Stadtteil'].isin(selected_stadtteile)]

    # Generate lasso coordinates
    lasso_data = {
        "lassoPoints": [
            {"lat": lat, "lon": lon} for lat, lon in zip(filtered_df['Latitude'], filtered_df['Longitude'])
        ]
    }
    return lasso_data

@callback(
    Output("page-reloader", "href"),
    [Input("reset-filters-button", "n_clicks")]
)
def reload_page(n_clicks):
    if n_clicks:
        return "/dashboard"  # Adjust to match the path of your dashboard
    return dash.no_update
