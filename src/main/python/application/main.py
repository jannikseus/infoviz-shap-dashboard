import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger('dashboard')
logger.info(f"Starte die Dash-App unter http://127.0.0.1:8050/")
app = Dash(__name__, use_pages=True, external_stylesheets=[dbc.themes.MINTY])

app.layout = html.Div([
    html.H1('Verkehrsunfalldaten Mainz'),
    html.Div([
        html.Div(
            dcc.Link(f"{page['name']}: {page['path']}", href=page["relative_path"])
        ) for page in dash.page_registry.values()
    ]),
    dash.page_container
])

if __name__ == "__main__":
    app.run(debug=True, port=8050)
