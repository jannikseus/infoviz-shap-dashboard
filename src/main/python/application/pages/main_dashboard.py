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


@callback(
    Output('mapbox', 'figure'),
    [
        Input('year-range-slider', 'value'),
        Input('crashtype-check-list', 'value'),
        Input('crashkind-check-list', 'value'),
        Input('lightconditions-check-list', 'value'),
        Input('streetconditions-check-list', 'value'),
        Input('streettype-check-list', 'value'),
    ])
def plot_crash_location(date_range, crashtype_list, crashkind_list, light_conditions_list, street_conditions_list,
                        streettype_list):
    start_date = pd.to_datetime(f'{date_range[0]}-01-01')
    end_date = pd.to_datetime(f'{date_range[1]}-12-31')

    filtered_df = df[
        (df['Datum'] >= start_date) &
        (df['Datum'] <= end_date) &
        (df['Unfalltyp_Label'].isin(crashtype_list)) &
        (df['Unfallart_Label'].isin(crashkind_list)) &
        (df['Straßenverhältnisse_Label'].isin(street_conditions_list)) &
        (df['Lichtverhältnisse_Label'].isin(light_conditions_list)) &
        (df['Straßenart_Label'].isin(streettype_list))
        ]

    fig = px.scatter_mapbox(
        filtered_df,
        lat=filtered_df['Latitude'], lon=filtered_df['Longitude'],
        zoom=11, height=600, title=None, opacity=.5,
        center={'lat': crash_data.center_lat, 'lon': crash_data.center_long},
        mapbox_style="carto-positron",
        hover_data={
            'Datum': True,
            'Unfalltyp_Label': True,
            'Unfallart_Label': True,
            'Lichtverhältnisse_Label': True,
            'Straßenverhältnisse_Label': True,
            'Straßenart_Label': True,

            'Straßenart': False,
            'Unfalltyp': False,
            'Lichtverhältnisse': False,
            'Straßenverhältnisse': False,
            'Monat': False,
            'Stunde': False,
            'Latitude': False,
            'Longitude': False
        },
        color_discrete_map=color_discrete_map  # Apply color mapping for consistent colors
    )

    fig.update_layout(margin={"r": 0, "l": 0, "b": 20})
    fig['layout']['uirevision'] = 'unchanged'  # to preserve the ui setting such as zoom and panning in the update
    return fig


""" Create the layout of the web-based dashboard using dash bootstrap components and dash core components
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
                                               style={"marginLeft": "10px"})
                                ],
                                style={"marginLeft": "10px", "marginBottom": "10px"}
                                # Align below and to the left of the map
                            ),
                            width="auto"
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
                            id='year-range-slider',
                            min=crash_data.date_min.year,
                            max=crash_data.date_max.year,
                            step=1,
                            value=[crash_data.date_min.year, crash_data.date_max.year],
                            marks={crash_data.date_min.year: str(crash_data.date_min.year),
                                   crash_data.date_max.year: str(crash_data.date_max.year)},

                            tooltip={'always_visible': True, 'placement': 'bottom'}
                        ),
                        html.Div(id='year-range-text', style={'marginTop': '10px'})  # Year range text feedback
                    ],
                    style={'marginTop': '20px', 'paddingLeft': '10px', 'paddingRight': '20px'}
                ),
                width=12  # Slider spans full width
            )
        ),
    ]
)

layout = dbc.Container(rows, fluid=True)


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
    Output('year-range-text', 'children'),
    [Input('year-range-slider', 'value')]
)
def update_output(value):
    return f'From {value[0]} to {value[1]}'
