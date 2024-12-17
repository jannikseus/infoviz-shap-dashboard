from dash import dcc, html

from src.main.python.application.html.html_element_loader import date_picker_range, dropdown_crash_types, \
    dropdown_car_types, \
    dropdown_shap_class, dropdown_sample_index, dropdown_select_features, line_chart_accidents_per_hour, \
    bar_chart_accidents_by_vehicle, bar_chart_accidents_by_type, pie_chart_accidents_dist, scatter_plot_correlations, \
    pie_chart_accident_types_by_year, pie_chart_accident_types_by_day, parallel_coordinates_plot,confusion_matrix_heatmap
    #pie_chart_accidents_dist_unfallklasse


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

    #### IBRAHIM

        # 1. Line Chart: Accidents by Hour
        line_chart_accidents_per_hour,
        dcc.Graph(id='line-chart-hourly'),

        # 2. Pie Chart for Accident Types by Weekday (monthly/year filter)
        pie_chart_accident_types_by_day,
        dcc.Graph(id='pie-chart-weekly'),

        # 3. Heatmap: Accidents by Hour and Type
        html.Div(id='heatmap-hour-type-container', children=[dcc.Graph(id='heatmap-hour-type')]),

        # 4. Parallel Coordinates Plot
        parallel_coordinates_plot,
        dcc.Graph(id='parallel-coords-plot'),

        # 5. Confusion Matrix: Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
        confusion_matrix_heatmap,
        dcc.Graph(id='confusion-matrix-heatmap'), # إضافة عنصر الواجهة للـ Heatmap الجديد

        # 6. Bar Chart: Accidents by Type per Month with Year filter
        bar_chart_accidents_by_type,
        html.Div(id='bar-chart-type-container', children=[dcc.Graph(id='bar-chart-type-monthly')]),

        # 7. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
        pie_chart_accidents_dist,
        dcc.Graph(id='pie-chart-severity'),
        #
        #  # 77. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
        #  pie_chart_accidents_dist_unfallklasse,
        # dcc.Graph(id='pie-chart-unfallklasse'),  # عنصر الرسم البياني الجديد
        # # dcc.Graph(id='pie-chart-severity'),



        # 8. Bar Chart: Accidents by Vehicle Type per Month with Year filter
        bar_chart_accidents_by_vehicle,
        html.Div(id='bar-chart-vehicle-container', children=[dcc.Graph(id='bar-chart-vehicle-monthly')]),

        # 9. Pie Chart for Accident Types by Year (monthly)
        pie_chart_accident_types_by_year,
        dcc.Graph(id='pie-chart-monthly'),

        # 10. Scatter Plot: Correlation between Lighting, Road Conditions, and Accident Type
        scatter_plot_correlations,
        html.Div(id='scatter-speed-accidents-container', children=[dcc.Graph(id='scatter-speed-accidents')]),

    ])
