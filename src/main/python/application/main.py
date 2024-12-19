import dash
from dash import Dash, html, dcc, Output, Input
import dash_bootstrap_components as dbc
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger('dashboard')
logger.info(f"Starte die Dash-App unter http://127.0.0.1:8050/")
app = Dash(__name__, use_pages=True, suppress_callback_exceptions=True, external_stylesheets=[dbc.themes.MINTY])

app.layout = html.Div([
    html.H1("Dashboard: Analyse von Verkehrsunfalldaten in Mainz"),
    html.H6("Dashboarderstellung: Jannik Seus, Ibrahim Albarri, Anas Mesbah"),
    html.H6("Datensatzbereitstellung: Cédric Roussell, Klaus Böhm"),
    dcc.Tabs(
        id="tabs",
        value=list(dash.page_registry.keys())[0],  # Default to the first page's key
        children=[
            dcc.Tab(label=page['name'], value=key)  # Use keys as tab values
            for key, page in dash.page_registry.items()
        ]
    ),
    html.Div(id="page-content"),  # Page content container
], style={"padding": "20px"})

@app.callback(
    Output("page-content", "children"),
    Input("tabs", "value")
)
def render_page(tab_path):
    return dash.page_registry[tab_path]["layout"]

if __name__ == "__main__":
    app.run(debug=True, port=8050)
