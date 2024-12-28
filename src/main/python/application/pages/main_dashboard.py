import pandas as pd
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

""" Create a figure containing the map layer superimposed with the car crashes data
    Parameters are for the data filtering according to the year range (year_range)
    and the crash type (type_list)
"""

rows = html.Div(
    [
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
                                    dbc.Button("🝖 Filter", id="open-offcanvas-filter", n_clicks=0),
                                    dbc.Button("🛈 Legende", id="open-offcanvas-legend", n_clicks=0,
                                               style={"marginLeft": "10px"}),
                                    dbc.Button("▶⏸ Play/Pause", id="play-button", n_clicks=0, style={'marginLeft': '20px'}),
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
                            min=int(df['Datum'].min().timestamp()),
                            max=int(df['Datum'].max().timestamp()),
                            step=86400,  # One day in seconds
                            value=[
                                int(df['Datum'].min().timestamp()),
                                int(df['Datum'].max().timestamp())
                            ],
                            marks={
                                int(pd.Timestamp(date).timestamp()): {"label": date.strftime("%Y-%m-%d"),
                                                                      "style": {"transform": "rotate(90deg)",
                                                                                'marginTop': '25px'}}
                                for date in sorted(df['Datum'].dt.date.unique())
                            },
                            tooltip={'always_visible': False, 'placement': 'bottom'}
                        ),
                        ],
                    style={'marginTop': '20px', 'paddingLeft': '10px', 'paddingRight': '20px'}
                ),
                width=12  # Slider spans full width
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
    ]
)
def plot_crash_location(date_range, crashtype_list, crashkind_list, light_conditions_list, street_conditions_list,
                        streettype_list):
    # Filter data based on other filter selections
    filtered_df = df[
        (df['Unfalltyp_Label'].isin(crashtype_list)) &
        (df['Unfallart_Label'].isin(crashkind_list)) &
        (df['Straßenverhältnisse_Label'].isin(street_conditions_list)) &
        (df['Lichtverhältnisse_Label'].isin(light_conditions_list)) &
        (df['Straßenart_Label'].isin(streettype_list))
        ]


    # Handle slider value timestamps
    start_date = pd.Timestamp.fromtimestamp(date_range[0])
    end_date = pd.Timestamp.fromtimestamp(date_range[1])
    filtered_df = filtered_df[
        (filtered_df['Datum'] >= start_date) &
        (filtered_df['Datum'] <= end_date)
        ]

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
def update_output(n_intervals, current_value):
    start_timestamp = current_value[0]
    max_timestamp = int(df['Datum'].max().timestamp())
    min_timestamp = int(df['Datum'].min().timestamp())

    # Compute new end timestamp based on intervals
    increment_seconds = 30.44 * 24 * 60 * 60  # Approximate monthly increment in seconds
    new_end_timestamp = min_timestamp + n_intervals * increment_seconds

    # Ensure end timestamp does not exceed the max allowed range
    if new_end_timestamp > max_timestamp:
        new_end_timestamp = max_timestamp

    # Return updated slider value
    return [start_timestamp, int(new_end_timestamp)]

@callback(
    Output("interval-update", "disabled"),
    Input("play-button", "n_clicks"),
    State("interval-update", "disabled"),
)
def toggle(n, playing):
    if n:
        return not playing
    return playing
