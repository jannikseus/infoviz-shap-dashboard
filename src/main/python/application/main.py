import dash
from dash import Dash, html, dcc, Output, Input, callback
import dash_bootstrap_components as dbc
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger('dashboard')
logger.info(f"Starte die Dash-App unter http://127.0.0.1:8050/")
app = Dash(__name__, use_pages=True, suppress_callback_exceptions=True, external_stylesheets=[dbc.themes.MINTY])

app.layout = html.Div([
    html.H1("Dashboard: Analyse von Verkehrsunfalldaten in Mainz"),
    html.H6("Dashboarderstellung: Jannik Seus, Ibrahim Albarri, Anas Mesbah"),
    html.H6("Datensatzbereitstellung: Cédric Roussel, Klaus Böhm"),
    dcc.Location(id="url", refresh=False),  # For URL tracking
    dcc.Tabs(
        id="tabs",
        value="/",  # Default to home
        children=[
            dcc.Tab(label=page['name'], value=page['relative_path'])
            for page in dash.page_registry.values()
        ]
    ),
    html.Div(id="page-content"),  # Page content container
], style={"padding": "20px"})

@app.callback(
    Output("page-content", "children"),
    Input("tabs", "value")
)
def render_page(tab_path):
    """Render the page content."""
    for key, page in dash.page_registry.items():
        if tab_path == page["relative_path"]:
            return page["layout"]
    return html.Div("Page not found")

@callback(
    Output("tabs", "value"),
    Input("url", "pathname")
)
def sync_tabs_with_url(pathname):
    """Set the active tab based on the URL."""
    for key, page in dash.page_registry.items():
        if pathname == page["relative_path"]:
            return page["relative_path"]
    return list(dash.page_registry.values())[0]["relative_path"]


if __name__ == "__main__":
    app.run(debug=True, port=8050)
