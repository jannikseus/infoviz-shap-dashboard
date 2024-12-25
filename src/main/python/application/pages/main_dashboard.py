import plotly.express as px
import logging.config
import dash
from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc

from src.main.python.application.data.data_loader import crash_data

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
        Input('type-check-list', 'value')
    ])
def plot_crash_location(year_range, type_list):
    # filter
    pdf = df[(df['Jahr'] >= year_range[0]) & (df['Jahr'] <= year_range[1]) & (
        df['Unfalltyp_Label'].isin(type_list))]
    # create the interactive map
    fig = px.scatter_mapbox(pdf, lat=pdf['Latitude'], lon=pdf['Longitude'], color='Unfalltyp',
                            zoom=8, height=600, title=None, opacity=.5,
                            color_discrete_map=color_discrete_map,
                            center={'lat': crash_data.center_lat, 'lon': crash_data.center_long}
                            )
    fig.update_layout(mapbox_style='open-street-map', margin={"r": 0, "l": 0, "b": 20})
    #fig.update_layout(mapbox_style="dark")
    fig['layout']['uirevision'] = 'unchanged'  # to preserve the ui setting such as zoom and panning in the update
    return fig


""" Create the layout of the web-based dashboard using dash bootstrap components and dash core components
"""
rows = html.Div(
    [
        dbc.Row(dbc.Col(html.Div([
        ], style={'textAlign': 'center', 'marginTop': 40, 'marginBottom': 40}))),
        dbc.Row(
            [
                dbc.Col(html.Div(
                    id='div-sidebar', children=[
                        dbc.Card(dbc.CardBody([
                            html.H6(children='Years'),
                            dcc.RangeSlider(crash_data.year_min, crash_data.year_max, 1,
                                            value=[crash_data.year_min, crash_data.year_max],
                                            marks={crash_data.year_min: str(crash_data.year_min),
                                                   crash_data.year_max: str(crash_data.year_max)},
                                            id='year-range-slider'),
                            html.Div(id='year-range-text')])
                        ),
                        dbc.Card(dbc.CardBody(
                            [
                                html.H6(children='Crash Types'),
                                dbc.Checklist(crash_data.crashtype_list, crash_data.crashtype_list,
                                              id='type-check-list')
                            ])
                        )
                    ], style={'marginLeft': 20, 'marginRight': 20}), width=3),
                dbc.Col(html.Div(id='div-body', children=[
                    dcc.Graph(id='mapbox')
                ]), width=9),
            ]
        ),
    ]
)
layout = dbc.Container(rows, fluid=True)  # the dbc container is essential as the root for other dbc layout

""" the callback function for updating the year range slider
"""


@callback(
    Output('year-range-text', 'children'),
    [Input('year-range-slider', 'value')])
def update_output(value):
    return 'From {} to {}'.format(value[0], value[1])
