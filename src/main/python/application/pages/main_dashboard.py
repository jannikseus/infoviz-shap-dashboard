import pandas as pd
import numpy as np
import plotly.express as px
import logging.config
import dash
from dash import html, dcc, Input, Output, State, callback
import dash_bootstrap_components as dbc

from src.main.python.application.data.data_loader import crash_data, UNFALLTYP_MAPPING, STRASSENART_MAPPING, \
    STRASSENVERHAELTNISSE_MAPPING, LICHTVERHAELTNISSE_MAPPING, UNFALLART_MAPPING

logger = logging.getLogger('main dashboard')
dash.register_page(__name__, path='/dashboard')

# layout = get_dashboard_layout(Page.MAIN_DASHBOARD)


df = crash_data.df

color_discrete_map = dict(zip(crash_data.crashtype_list, px.colors.qualitative.Plotly[:len(crash_data.crashtype_list)]))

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

rows = html.Div(
    [
        dbc.Row(
            [dbc.Col(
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
                    ],
                    style={'marginBottom': '20px'}
                ),
                width=5,
            ),
                dbc.Col(

                    html.Div(
                        children=[
                            html.H6("Confusion Matrix: Unfallklasse Wahr ↔ Bestimmt",
                                    style={'marginBottom': '0px', 'marginTop': '0px'}),
                            dcc.Store(id='confusion-matrix-filters', data={'filters': initial_filters}),
                            dcc.Graph(id='interactive-confusion-matrix', config={'displayModeBar': False},
                                      style={'width': '80%', 'height': '350px'}),
                        ],
                    ), width="auto")]),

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
                                    html.H5("Unfalltypen"),
                                    dbc.Checklist(
                                        crash_data.crashtype_list,
                                        crash_data.crashtype_list,
                                        id='crashtype-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Unfallarten"),
                                    dbc.Checklist(
                                        crash_data.crashkind_list,
                                        crash_data.crashkind_list,
                                        id='crashkind-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Straßenverhältnisse"),
                                    dbc.Checklist(
                                        crash_data.streetconditions_list,
                                        crash_data.streetconditions_list,
                                        id='streetconditions-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Lichtverhältnisse"),
                                    dbc.Checklist(
                                        crash_data.lightconditions_list,
                                        crash_data.lightconditions_list,
                                        id='lightconditions-check-list',
                                        inline=False,
                                        style={"marginBottom": "20px"}
                                    ),
                                    html.H5("Strassenarten"),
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
    ]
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
        Input('confusion-matrix-filters', 'data')
    ]
)
def plot_crash_location(date_range, crashtype_list, crashkind_list, light_conditions_list, street_conditions_list,
                        streettype_list, uncertainty_range, daytime_range, confusion_matrix_store):
    filtered_df = apply_filter_on_df(confusion_matrix_store, crashkind_list, crashtype_list, date_range, daytime_range,
                                     light_conditions_list, street_conditions_list, streettype_list, uncertainty_range)

    # Build the map figure
    fig = px.scatter_mapbox(
        filtered_df,
        lat='Latitude', lon='Longitude',
        zoom=11, height=600,
        title=None, opacity=.5,
        center={'lat': crash_data.center_lat, 'lon': crash_data.center_long},
        mapbox_style="carto-positron",
        hover_data={
            'Datum': True,
            'Unfalltyp_Label': True,
            'Unfallart_Label': True,
            'Lichtverhältnisse_Label': True,
            'Straßenverhältnisse_Label': True,
            'Straßenart_Label': True,
            'Latitude': False,
            'Longitude': False
        },
        color_discrete_map=color_discrete_map
    )

    fig.update_layout(margin={"r": 0, "l": 0, "b": 20})
    fig['layout']['uirevision'] = 'unchanged'

    return fig


def apply_filter_on_df(confusion_matrix_store, crashkind_list, crashtype_list, date_range, daytime_range,
                       light_conditions_list, street_conditions_list, streettype_list, uncertainty_range):
    start_date, end_date = unique_dates[date_range[0]], unique_dates[date_range[1]]
    min_uncertainty, max_uncertainty = uncertainty_range
    active_confusion_matrix_filters = confusion_matrix_store.get('filters', [])
    confusion_filter = pd.Series([False] * len(df))
    for af in active_confusion_matrix_filters:
        confusion_filter |= (
                (df['Unfallklasse Wahr'] == af['wahr']) &
                (df['Unfallklasse Bestimmt'] == af['bestimmt'])
        )
    # Filter data based on other filter selections
    filtered_df = df[
        (df['Unfalltyp_Label'].isin(crashtype_list))
        & (df['Unfallart_Label'].isin(crashkind_list))
        & (df['Straßenverhältnisse_Label'].isin(street_conditions_list))
        & (df['Lichtverhältnisse_Label'].isin(light_conditions_list))
        & (df['Straßenart_Label'].isin(streettype_list))
        & (df['Datum'] >= start_date)
        & (df['Datum'] <= end_date)
        & (df['Unsicherheits-Score'] >= min_uncertainty)
        & (df['Unsicherheits-Score'] <= max_uncertainty)
        & (df['Stunde'] >= daytime_range[0])
        & (df['Stunde'] <= daytime_range[1])
        & confusion_filter
        ]
    return filtered_df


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
        Input('interactive-confusion-matrix', 'clickData')
    ],
    [State('confusion-matrix-filters', 'data')]
)
def update_confusion_matrix(date_range,
        uncertainty_range, daytime_range, crashtype_list, crashkind_list,
        light_conditions_list, street_conditions_list, streettype_list, click_data, filter_store
):
    active_filters = filter_store.get('filters', [])
    if not active_filters:
        active_filters = [
            {'wahr': wahr, 'bestimmt': bestimmt}
            for wahr in [0, 1, 2]  # All values for Unfallklasse Wahr
            for bestimmt in [0, 1, 2]  # All values for Unfallklasse Bestimmt
        ]
    filtered_df = apply_filter_on_df({'filters': active_filters}, crashkind_list, crashtype_list, date_range, daytime_range,
                                     light_conditions_list, street_conditions_list, streettype_list, uncertainty_range)

    # Process click data for toggle functionality
    if click_data:
        x, y = click_data['points'][0]['x'], click_data['points'][0]['y']
        selected_filter = {'wahr': int(y), 'bestimmt': int(x)}
        if selected_filter in active_filters:
            active_filters.remove(selected_filter)  # Unselect
        else:
            active_filters.append(selected_filter)  # Select

    # Generate confusion matrix
    confusion_matrix = pd.crosstab(
        filtered_df['Unfallklasse Wahr'],
        filtered_df['Unfallklasse Bestimmt']
    )

    # Create a mask for active filters
    mask = pd.DataFrame(False, index=confusion_matrix.index, columns=confusion_matrix.columns)
    for af in active_filters:
        mask.loc[af['wahr'], af['bestimmt']] = True

    # Flatten data and mask for Plotly
    flat_values = confusion_matrix.values.flatten()
    flat_mask = mask.values.flatten()

    # Adjust colors: Unselected cells get a fixed "gray" value
    colors = ['gray' if not is_active else value
              for value, is_active in zip(flat_values, flat_mask)]

    # Reshape for heatmap
    confusion_matrix_colored = pd.DataFrame(
        data=np.array(colors).reshape(confusion_matrix.shape),
        index=confusion_matrix.index,
        columns=confusion_matrix.columns,
    )

    # Build figure
    fig = px.imshow(
        confusion_matrix,
        labels=dict(x="Bestimmt", y="Wahr", color="Anzahl"),
        color_continuous_scale="Blues"
    )

    # Apply grayed-out cells
    fig.update_traces(
        z=confusion_matrix_colored.values,
        text=confusion_matrix.values,
        texttemplate="%{text}",
        showscale=True  # Keep scale for selected cells only
    )
    fig.layout.xaxis.fixedrange = True

    return fig, {'filters': active_filters}
