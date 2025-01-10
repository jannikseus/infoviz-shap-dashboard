from enum import Enum

from dash import dcc, html

from src.main.python.application.html.html_element_loader import date_picker_range, dropdown_crash_types, \
    dropdown_car_types, \
    radio_items_shap_class, dropdown_shap_sample_index, line_chart_accidents_per_hour, \
    bar_chart_accidents_by_vehicle, bar_chart_accidents_by_type, pie_chart_accidents_dist, scatter_plot_correlations, \
    pie_chart_accident_types_by_year,  Bar_Chart_by_Unfallart,\
    pie_chart_accident_types_by_day, parallel_coordinates_plot, \
    confusion_matrix_heatmap, dropdown_select_features, interaction_selector, feature_selector, Bar_Chart_for_Accedents\


class Page(Enum):
    MAIN_DASHBOARD = 0
    STATISTICAL_ANALYSIS = 1,
    MACHINE_LEARNING = 2,
    SHAP_ANALYSIS = 3


def get_dashboard_layout(page: Page = Page.MAIN_DASHBOARD):
    if page == Page.MAIN_DASHBOARD:
        return html.Div([
            html.H2("Main Dashboard: Analyse von Verkehrsunfalldaten in Mainz"),

            #dcc.Graph(id='mapbox'),
        ])

    if page == Page.STATISTICAL_ANALYSIS:
        return html.Div([
            html.H2("Explorative und statistische Analyse"),

            # DatePickerRange für Zeitraum
            # date_picker_range,

            # Dropdown für Unfalltypen
            # dropdown_crash_types,

            # Dropdown für Fahrzeugtypen
            # dropdown_car_types,

            # Heatmap anzeigen
            # dcc.Graph(id='heatmap'),

            # dcc.Graph(id='pie-chart'),

            #### IBRAHIM

            # 1. Line Chart: Accidents by Hour
            line_chart_accidents_per_hour,
            dcc.Graph(id='line-chart-hourly'),

            # 2. Pie Chart for Accident Types by Weekday (monthly/year filter)
            pie_chart_accident_types_by_day,
            dcc.Graph(id='pie-chart-weekly'),

            # 3. Heatmap: Accidents by Hour and Type
            html.Div(id='heatmap-hour-type-container', children=[dcc.Graph(id='heatmap-hour-type')]),

            # 6. Bar Chart: Accidents by Type per Month with Year filter
            bar_chart_accidents_by_type,
            html.Div(id='bar-chart-type-container', children=[dcc.Graph(id='bar-chart-type-monthly')]),

            # 7. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
            pie_chart_accidents_dist,
            dcc.Graph(id='pie-chart-severity'),

            # 8. Bar Chart: Accidents by Vehicle Type per Month with Year filter
            bar_chart_accidents_by_vehicle,
            html.Div(id='bar-chart-vehicle-container', children=[dcc.Graph(id='bar-chart-vehicle-monthly')]),

            # 9. Pie Chart for Accident Types by Year (monthly)
            pie_chart_accident_types_by_year,
            dcc.Graph(id='pie-chart-monthly'),

            # 10. Scatter Plot: Correlation between Lighting, Road Conditions, and Accident Type (without filter).
            scatter_plot_correlations,
            html.Div(id='scatter-speed-accidents-container', children=[dcc.Graph(id='scatter-speed-accidents')]),

            # Callback 11: Bar Chart for Distribution of Accidents by Street Name with Year, Month, and Severity filters
            Bar_Chart_for_Accedents,
            html.Div(id='bar-chart-street-container', children=[dcc.Graph(id='bar-chart-street')]),

            # Bar Chart 12: Accidents by Unfallart per Month and Year filter instead of pie chart 9
            Bar_Chart_by_Unfallart,
            dcc.Graph(id='bar-chart-unfallarten'),

            # DatePickerRange für Zeitraum
            date_picker_range,

            # Dropdown für Unfalltypen
            dropdown_crash_types,

            # Dropdown für Fahrzeugtypen
            dropdown_car_types,

            # Heatmap anzeigen
            dcc.Graph(id='heatmap'),

            dcc.Graph(id='pie-chart'),

        ])

    if page == Page.MACHINE_LEARNING:
        return html.Div([
            html.H2("Analyse der ML-Daten"),

            # 4. Parallel Coordinates Plot
            parallel_coordinates_plot,
            dcc.Graph(id='parallel-coords-plot'),

            # 5. Confusion Matrix: Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
            confusion_matrix_heatmap,
            dcc.Graph(id='confusion-matrix-heatmap'),  # إضافة عنصر الواجهة للـ Heatmap الجديد
        ])

    if page == Page.SHAP_ANALYSIS:
        return html.Div([
            html.H2("Analyse der Shap-Values"),
            # SHAP Waterfall
            html.H3("SHAP Waterfall Plot", style={'margin-top': '40px'}),

            # Radio Items to select SHAP class (0, 1, 2)
            radio_items_shap_class,

            # Dropdown to select sample index
            dropdown_shap_sample_index,

            # Checklist to select features
            dropdown_select_features,

            # SHAP waterfall plot
            html.Div([
                dcc.Graph(id='shap-waterfall')
            ], style={'margin': '20px'}),

            # SHAP Summary Plot
            html.H3("SHAP Summary Plot", style={"text-align": "center"}),

            # Graph for SHAP summary plot
            html.Div([
                dcc.Graph(id="shap-summary-plot", style={"margin": "20px"})
            ], style={'margin': '20px'}),

            # SHAP Force Plot
            html.H3("SHAP Force Plot", style={"text-align": "center"}),

            html.Div([
                dcc.Graph(id='shap-force-plot')
            ], style={'margin': '20px'}),

            # SHAP Dependence Plot
            html.H3("SHAP Dependence Plot", style={"text-align": "center"}),
            feature_selector,
            interaction_selector,
            html.Div([
                dcc.Graph(id='shap-dependence-plot', style={'margin': '20px'}),
            ]),

            # SHAP heatmap
            html.H3("SHAP Heatmap", style={"text-align": "center"}),
            html.Div([
                dcc.Graph(id='shap-heatmap-plot', style={'margin': '20px'})
            ]),

            # SHAP bar plot
            html.H3("SHAP Bar Plot", style={"text-align": "center"}),
            html.Div([
                dcc.Graph(id='shap-avg-plot', style={'margin': '20px'})
            ]),


            # SHAP geospatial map
            html.H3("SHAP Geospatial Shap Value Visualization", style={"text-align": "center"}),
            html.Div([
                dcc.Graph(id='geospatial-shap-map', style={'margin': '20px'})
            ])
        ])
