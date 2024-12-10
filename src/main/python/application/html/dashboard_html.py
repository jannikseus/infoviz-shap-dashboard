from dash import dcc, html

from src.main.python.application.html.html_element_loader import date_picker_range, dropdown_crash_types, dropdown_car_types, \
    dropdown_shap_class, dropdown_sample_index, dropdown_select_features


def get_dashboard_html():
    return html.Div([
        html.H1("Dashboard: Verkehrsunfalldaten"),

        # DatePickerRange für Zeitraum
        date_picker_range,

        # Dropdown für Unfalltypen
        dropdown_crash_types,

        # Dropdown für Fahrzeugtypen
        dropdown_car_types,

        # Heatmap anzeigen
        dcc.Graph(id='heatmap'),

        # SHAP Waterfall Section
        html.H3("SHAP Waterfall Plot", style={'margin-top': '40px'}),

        # Dropdown to select sample index
        dropdown_shap_class,
        dropdown_sample_index,

        # Checklist to select features
        dropdown_select_features,

        # SHAP waterfall plot
        html.Div([
            dcc.Graph(id='shap-waterfall')
        ], style={'margin': '20px'}),
    ])
