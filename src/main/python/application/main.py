import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger('dashboard')
logger.info(f"Starte die Dash-App unter http://127.0.0.1:8050/")
app = Dash(__name__, use_pages=True, suppress_callback_exceptions=False, external_stylesheets=[dbc.themes.LUX])

nav = dbc.Nav(
    [
        dbc.NavItem(dbc.NavLink("Home", active="exact", href="/")),
        dbc.NavItem(dbc.NavLink("Map Visualization", active="exact", href="/dashboard")),
        dbc.NavItem(dbc.NavLink("Statistische Analyse", active="exact", href="/dashboard/statistical")),
        dbc.NavItem(dbc.NavLink("Machine Learning Analyse", active="exact", href="/dashboard/machine-learning")),
        dbc.NavItem(dbc.NavLink("SHAP Values Analyse", active="exact", href="/dashboard/shap", disabled=True)),
    ],
    pills=True,
    fill=True,
    className="border my-4"
)

app.layout = dbc.Container(
    [
        html.Div([
            html.H1("Dashboard: Analyse von Verkehrsunfalldaten in Mainz"),
            html.H6("Dashboarderstellung: Jannik Seus, Ibrahim Albarri, Anas Mesbah"),
            html.H6("Datensatzbereitstellung: Cédric Roussel, Prof. Dr.-Ing. Klaus Böhm"),
            dcc.Location(id="url", refresh=False),
            html.Div(id="page-content"),
        ], style={"padding": "20px"}),
        nav,
        dash.page_container
    ], fluid=True, style={"padding": "30px"}
)

if __name__ == "__main__":
    app.run(debug=False, port=8050)
