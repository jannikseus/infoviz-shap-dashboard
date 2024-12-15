from dash import Dash, Input, Output
import plotly.express as px
import pandas as pd
import logging.config
import plotly.graph_objects as go

from src.main.python.application.html.dashboard_html import get_dashboard_html
from src.main.python.application.data.data_loader import data

logger = logging.getLogger('dashboard')

# Dash-App initialisieren
app = Dash()
app.layout = get_dashboard_html()


# Color mapping to ensure consistent colors across visualizations
color_mapping = {
    "Fahrunfall": "#1f77b4",               # Blue
    "Abbiegeunfall": "#ff7f0e",             # Orange
    "Einbiegen / Kreuzen-Unfall": "#2ca02c",  # Green
    "Überschreiten-Unfall": "#d62728",      # Red
    "Unfall durch ruhenden Verkehr": "#9467bd", # Purple
    "Unfall im Längsverkehr": "#8c564b",    # Brown
    "sonstiger Unfall": "#e377c2"           # Pink
}


# Callback für die interaktive Heatmap mit Datumsauswahl und Fahrzeugtyp
@app.callback(
    Output('heatmap', 'figure'),
    [Input('unfalltyp-filter', 'value'),
     Input('vehicle-type-filter', 'value'),
     Input('date-range-picker', 'start_date'),
     Input('date-range-picker', 'end_date')]
)
def update_heatmap(selected_types, selected_vehicle_types, start_date, end_date):

 


    # Daten nach Zeitraum filtern
    filtered_data = data[(data['Datum'] >= start_date) & (data['Datum'] <= end_date)]
    logger.info(f"Zeitraum gefiltert von {start_date} bis {end_date}")

    # Filter anwenden für Unfalltypen
    if selected_types:
        logger.info(f"Filtere auf Unfalltypen: {selected_types}")
        filtered_data = filtered_data[filtered_data['Unfalltyp_Label'].isin(selected_types)]
    else:
        logger.info("Keine Filter auf Unfalltypen angewendet.")

    # Filter anwenden für Fahrzeugtypen
    if selected_vehicle_types:
        logger.info(f"Filtere auf Fahrzeugtypen: {selected_vehicle_types}")
        filtered_data = filtered_data[filtered_data[selected_vehicle_types].eq(1).any(axis=1)]
    else:
        logger.info("Keine Filter auf Fahrzeugtypen angewendet.")

    # Heatmap erstellen
    fig = px.scatter_mapbox(
        filtered_data,
        lat='Latitude',
        lon='Longitude',
        color='Unfalltyp_Label',
        size_max=15,
        zoom=10,
        mapbox_style="carto-positron",
        title="Verkehrsunfälle nach Typen",
        hover_data={
            'Unfalltyp_Label': True,
            'Lichtverhältnisse': True,
            'Straßenverhältnisse': True,
            'Monat': True,
            'Stunde': True
        },
        color_discrete_map=color_mapping  # Apply color mapping for consistent colors
    )
    return fig

# JANNIK
@app.callback(
    Output('pie-chart', 'figure'),
    [Input('heatmap', 'selectedData'),
     Input('unfalltyp-filter', 'value'),
     Input('vehicle-type-filter', 'value'),
     Input('date-range-picker', 'start_date'),
     Input('date-range-picker', 'end_date')]
)
def update_pie_chart(selectedData, selected_types, selected_vehicle_types, start_date, end_date):
    # Filter the data based on date range
    filtered_data = data[(data['Datum'] >= start_date) & (data['Datum'] <= end_date)]
    
    # Apply filters for accident types and vehicle types
    if selected_types:
        filtered_data = filtered_data[filtered_data['Unfalltyp_Label'].isin(selected_types)]
    
    if selected_vehicle_types:
        filtered_data = filtered_data[filtered_data[selected_vehicle_types].eq(1).any(axis=1)]

    # If no selection is made, show distribution of entire filtered dataset
    if selectedData is None or 'points' not in selectedData or len(selectedData['points']) == 0:
        accident_distribution = filtered_data['Unfalltyp_Label'].value_counts()
        
        fig = px.pie(
            names=accident_distribution.index,
            values=accident_distribution.values,
            title=f"Verteilung der Unfalltypen (Gesamt: {len(filtered_data)})",
            hole=0.3,
            color_discrete_map=color_mapping
        )
        return fig

    # Extract latitude and longitude of selected points
    selected_points = selectedData['points']
    selected_lats = [point['lat'] for point in selected_points]
    selected_lons = [point['lon'] for point in selected_points]

    # Filter the data to include only the selected points
    selected_rows = filtered_data[
        (filtered_data['Latitude'].isin(selected_lats)) & 
        (filtered_data['Longitude'].isin(selected_lons))
    ]

    # Calculate the distribution of Unfalltyp_Label for the selected rows
    accident_distribution = selected_rows['Unfalltyp_Label'].value_counts()

    # If no rows are selected, display a default pie chart
    if accident_distribution.empty:
        return px.pie(
            values=[1], names=["Keine Auswahl"],
            title="Keine Auswahl getroffen"
        )

    # Create a pie chart for Unfalltyp_Label with color mapping
    fig = px.pie(
        names=accident_distribution.index,
        values=accident_distribution.values,
        title=f"Verteilung der Unfalltypen in der Auswahl (Anzahl: {len(selected_rows)})",
        hole=0.3,  # For a donut chart
        color_discrete_map=color_mapping  # Apply the same color mapping for consistency
    )

    return fig

#####################################################################


@app.callback(
    Output('shap-waterfall', 'figure'),
    [Input('sample-index-dropdown', 'value'),
     Input('shap-target-dropdown', 'value'),
     Input('feature-dropdown', 'value')]  # Ensure feature-checklist is passed as input
)
def update_shap_waterfall(sample_index, target_class, selected_features):
    """
    Callback to update the SHAP waterfall plot based on the selected sample and filtered features.
    """
    if sample_index is None or not selected_features:
        return go.Figure()

    # Get the SHAP values and base value for the selected sample
    row = data.iloc[sample_index]
    shap_values = [row[f"SHAP_{target_class}_{col}"] for col in selected_features]
    base_value = row[target_class]

    # Compute cumulative values for SHAP waterfall (base + incremental changes)
    cumulative_values = [base_value]
    for value in shap_values:
        cumulative_values.append(cumulative_values[-1] + value)

    # Create the figure
    fig = go.Figure()

    # Add house-shaped bars for each SHAP value
    for i, (shap_value, base) in enumerate(zip(shap_values, cumulative_values[:-1])):
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        # Rectangle (base of the house)
        fig.add_shape(
            type="rect",
            x0=i - 0.3,  # Rectangle left
            x1=i + 0.3,  # Rectangle right
            y0=min(base, end),  # Rectangle bottom (smallest y-value)
            y1=max(base, end),  # Rectangle top (largest y-value)
            fillcolor=color,
            line=dict(color=color),
            layer='between'
        )

        # Triangle (roof of the house)
        fig.add_trace(go.Scatter(
            x=[i - 0.3, i, i + 0.3],  # Triangle points: left, tip, right
            y=[
                max(base, end) if shap_value > 0 else min(base, end),
                max(base, end) + height if shap_value > 0 else min(base, end) - height,
                max(base, end) if shap_value > 0 else min(base, end)
            ],
            fill="toself",
            fillcolor=color,
            line=dict(color=color),
            mode="lines",
            showlegend=False
        ))

    # Add cumulative value points as text annotations
    fig.add_trace(go.Scatter(
        x=list(range(len(shap_values) + 1)),
        y=cumulative_values,
        mode="markers+text",
        text=[f"{val:.2f}" for val in cumulative_values],
        textposition="top center",
        textfont={'shadow':'auto'},
        marker=dict(size=1, color='rgba(0,0,0,0)'),  # Make the markers invisible
        showlegend=False
    ))

    # Update layout for readability
    fig.update_layout(
        title=f"SHAP Waterfall Plot for Sample {sample_index} and target class {target_class}",
        xaxis=dict(
            title="Features",
            tickvals=list(range(len(selected_features))),
            ticktext=selected_features
        ),
        yaxis=dict(title="SHAP Value Contribution to Prediction"),
        showlegend=False,
    )

    return fig

###### Ibrahim

# Callback 1: Line Chart for Hourly Accidents
@app.callback(
    Output('line-chart-hourly', 'figure'),
    [Input('day-type-dropdown', 'value')]
)
def update_line_chart_hourly(day_type):
    filtered_data = data[data['TagKategorie'] == day_type]
    hourly_data = filtered_data.groupby('Stunde').size().reset_index(name='counts')
    fig = px.line(hourly_data, x='Stunde', y='counts', title="Unfälle pro Stunde")
    return fig

# Callback 2: Pie Chart for Accident Types by Weekday (monthly/year filter)
@app.callback(
    Output('pie-chart-weekly', 'figure'),
    [Input('year-month-dropdown', 'value')]
)
def update_pie_chart_weekly(selected_year_month):
    if selected_year_month:
        selected_year, selected_month = map(int, selected_year_month.split('-'))
        filtered_data = data[(data['Jahr'] == selected_year) & (data['Monat'] == selected_month)]
        accidents_by_day = filtered_data.groupby('TagKategorie').size().reset_index(name='counts')
        accidents_by_day['TagKategorie'] = accidents_by_day['TagKategorie'].map({0: 'Feiertag', 1: 'Werktag'})
        fig = px.pie(
            accidents_by_day,
            values='counts',
            names='TagKategorie',
            title=f"Unfälle nach Wochentagen im {selected_year}-{selected_month}"
        )
        return fig
    return {}

# Callback 3: Heatmap for Accidents by Hour and Type
@app.callback(
    Output('heatmap-hour-type', 'figure'),
    [Input('heatmap-hour-type-container', 'children')]
)
def update_heatmap_hour_type(_):
    # قاموس لتحويل الأرقام إلى الأسماء المقابلة
    unfallart_names = {
        1: "Zusammenstoß mit anfahrendem/anhaltendem/ruhendem Fahrzeug",
        2: "Zusammenstoß mit vorausfahrendem/wartendem Fahrzeug",
        3: "Zusammenstoß mit seitlich in gleicher Richtung fahrendem Fahrzeug",
        4: "Zusammenstoß mit entgegenkommendem Fahrzeug",
        5: "Zusammenstoß mit einbiegendem/kreuzendem Fahrzeug",
        6: "Zusammenstoß zwischen Fahrzeug und Fußgänger",
        7: "Aufprall auf Fahrbahnhindernis",
        8: "Abkommen von Fahrbahn nach rechts",
        9: "Abkommen von Fahrbahn nach links",
        0: "Unfall anderer Art"
    }

    # تجميع البيانات حسب الساعة والنوع مع حساب عدد الحوادث
    heatmap_data = data.groupby(['Stunde', 'Unfallart']).size().reset_index(name='counts')

    # تحويل "Unfallart" إلى الأسماء المقابلة باستخدام القاموس
    heatmap_data['Unfallart'] = heatmap_data['Unfallart'].map(unfallart_names)

    # إنشاء الخريطة الحرارية
    fig = px.density_heatmap(
        heatmap_data,
        x='Stunde',
        y='Unfallart',
        z='counts',
        title="Heatmap der Vorfälle nach Stunde und Art",
        color_continuous_scale='Viridis'
    )

    return fig


# Callback 4: Parallel Coordinates Plot
@app.callback(
    Output('parallel-coords-plot', 'figure'),
    [Input('parallel-coords-columns', 'value')]
)
def update_parallel_coordinates(selected_columns):
    if not selected_columns or len(selected_columns) < 2:
        return {}  # Return an empty figure if less than 2 columns are selected

    # Create Parallel Coordinates Plot using Plotly
    fig = px.parallel_coordinates(
        data[selected_columns],
        color='Unsicherheits-Score',  # Assuming 'Unsicherheits-Score' for coloring
        color_continuous_scale=px.colors.diverging.Tealrose,
        labels={col: col for col in selected_columns},
        title="Parallel Coordinates Plot der gewählten Spalten"
    )
    return fig

# Callback 5: Confusion Matrix Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
@app.callback(
    Output('confusion-matrix-heatmap', 'figure'),  # الإخراج لرسم heatmap
    [Input('confusion-matrix-heatmap', 'id')]  # مجرد مدخل وهمي لتشغيل callback
)
def update_confusion_matrix(_):
    # إنشاء مصفوفة الارتباك بين 'Unfallklasse Wahr' و 'Unfallklasse Bestimmt'
    confusion_matrix = pd.crosstab(data['Unfallklasse Wahr'], data['Unfallklasse Bestimmt'])

    # إنشاء خريطة حرارية باستخدام Plotly Express
    fig = px.imshow(confusion_matrix,
                    labels=dict(x="Unfallklasse Bestimmt", y="Unfallklasse Wahr", color="Anzahl"),
                    title="Confusion Matrix zwischen 'Unfallklasse Wahr' und 'Unfallklasse Bestimmt'",
                    color_continuous_scale="Blues")

    # تخصيص المحور العمودي لعرض 0 و 1 و 2 فقط
    fig.update_yaxes(
        tickmode='array',  # تحديد طريقة عرض العلامات
        tickvals=[0, 1, 2],  # القيم التي تريد عرضها على المحور العمودي
        ticktext=['0', '1', '2']  # النص الذي سيظهر بجانب القيم
    )


    return fig


# Callback 6: Bar Chart for Accidents by Type per Month with Year filter
@app.callback(
    Output('bar-chart-type-monthly', 'figure'),
    [Input('year-dropdown-type', 'value')]
)
def update_bar_chart_type_monthly(selected_year):
    type_monthly_data = data[data['Jahr'] == selected_year].groupby(['Monat', 'Unfalltyp']).size().reset_index(name='counts')
    fig = px.bar(
        type_monthly_data,
        x='Monat',
        y='counts',
        color='Unfalltyp',
        title=f"Unfälle pro Monat nach Unfalltyp im Jahr {selected_year}"
    )
    return fig

# Callback 7: Pie Chart for Distribution of Accidents by Severity with Year and Month filter
@app.callback(
    Output('pie-chart-severity', 'figure'),
    [Input('year-dropdown-severity', 'value'),
     Input('month-dropdown-severity', 'value')]
)
def update_pie_chart_severity(selected_year, selected_month):
    # قيم افتراضية للسنة والشهر
    if selected_year is None:
        selected_year = 2022
    if selected_month is None:
        selected_month = 9

    # تصفية البيانات بناءً على السنة والشهر المحددين
    severity_data = data[(data['Jahr'] == selected_year) & (data['Monat'] == selected_month)]

    # عد القيم حسب "Unfallklasse Wahr"
    severity_data = severity_data['Unfallklasse Wahr'].value_counts().reset_index()
    severity_data.columns = ['Severity', 'Count']

    # قاموس يربط الأرقام بالنصوص
    severity_labels = {
        0: "Unfall mit Getöteten",
        1: "Unfall mit Schwerverletzten",
        2: "Unfall mit Leichtverletzten"
    }

    # استبدال الأرقام بالنصوص
    severity_data['Severity'] = severity_data['Severity'].map(severity_labels)

    # إنشاء الرسم البياني
    fig = px.pie(
        severity_data,
        names='Severity',
        values='Count',
        title=f"Verteilung der Unfallschwere im Monat {selected_month} und Jahr {selected_year}"
    )

    # تخصيص المظهر ومحتوى الـ hover
    fig.update_traces(
        textinfo="percent+label",
        marker=dict(colors=['blue', 'orange', 'red']),
        showlegend=True,
        hovertemplate="<b>%{label}</b>: %{percent} <br> Anzahl: %{value}"
    )

    return fig


# Callback 8: Bar Chart for Vehicle Type per Month with Year filter
@app.callback(
    Output('bar-chart-vehicle-monthly', 'figure'),
    [Input('year-dropdown', 'value')]
)
def update_bar_chart_vehicle_monthly(selected_year):
    vehicle_columns = ['IstPKW', 'IstRad', 'IstKrad', 'IstFuss', 'IstSonstig']
    filtered_data = data[data['Jahr'] == selected_year]
    monthly_data = filtered_data.groupby('Monat')[vehicle_columns].sum().reset_index()
    fig = px.bar(
        monthly_data,
        x='Monat',
        y=vehicle_columns,
        title=f"Unfälle pro Monat nach Fahrzeugtyp im Jahr {selected_year}",
        labels={'value': 'Anzahl der Unfälle', 'variable': 'Fahrzeugtyp'},
        barmode='group'
    )
    return fig


# Callback 9: Pie Chart for Accident Types by Year (monthly)
@app.callback(
    Output('pie-chart-monthly', 'figure'),
    [Input('year-dropdown-monthly', 'value')]
)
def update_pie_chart_monthly(selected_year):
    # البيانات الشهرية للسنة المختارة
    monthly_data = data[data['Jahr'] == selected_year]

    # قاموس لتغيير القيم الرقمية إلى نصوص توضيحية
    accident_type_mapping = {
        1: 'Zusammenstoß mit anfahrendem/anhaltendem/ruhendem Fahrzeug',
        2: 'Zusammenstoß mit vorausfahrendem/wartendem Fahrzeug',
        3: 'Zusammenstoß mit seitlich in gleicher Richtung fahrendem Fahrzeug',
        4: 'Zusammenstoß mit entgegenkommendem Fahrzeug',
        5: 'Zusammenstoß mit einbiegendem/kreuzendem Fahrzeug',
        6: 'Zusammenstoß zwischen Fahrzeug und Fußgänger',
        7: 'Aufprall auf Fahrbahnhindernis',
        8: 'Abkommen von Fahrbahn nach rechts',
        9: 'Abkommen von Fahrbahn nach links',
        0: 'Unfall anderer Art'
    }

    # استبدال القيم الرقمية بالنصوص
    monthly_data['Unfallart'] = monthly_data['Unfallart'].map(accident_type_mapping)

    # حساب أنواع الحوادث
    accident_types = monthly_data['Unfallart'].value_counts().reset_index()
    accident_types.columns = ['Accident Type', 'Count']

    # إنشاء المخطط الدائري
    fig = px.pie(
        accident_types,
        names='Accident Type',
        values='Count',
        title=f"Unfallarten im Jahr {selected_year}"
    )

    return fig
# Callback 10: Scatter Plot for Correlation between Lighting, Road Conditions, and Accident Type (without filter)
@app.callback(
    Output('scatter-speed-accidents', 'figure'),
    [Input('year-dropdown-speed', 'value')]
)
def update_scatter_speed_accidents(selected_year):
    # تصفية البيانات للسنة المختارة
    filtered_data = data[data['Jahr'] == selected_year]

    # تصفية البيانات بحيث تكون قيم Lichtverhältnisse و Straßenverhältnisse فقط ضمن 0, 1, 2
    filtered_data = filtered_data[(filtered_data['Lichtverhältnisse'].isin([0, 1, 2])) &
                                  (filtered_data['Straßenverhältnisse'].isin([0, 1, 2]))]

    # إنشاء المخطط المبعثر
    fig = px.scatter(
        filtered_data,
        x='Lichtverhältnisse',
        y='Straßenverhältnisse',
        color='Unfalltyp',
        title="Korrelation zwischen Lichtverhältnissen, Straßenverhältnissen und Unfalltyp",
        labels={'Lichtverhältnisse': 'Lichtverhältnisse', 'Straßenverhältnisse': 'Straßenverhältnisse'}
    )

    # ضبط المحاور لعرض فقط القيم 0 و 1 و 2
    fig.update_xaxes(tickvals=[0, 1, 2])
    fig.update_yaxes(tickvals=[0, 1, 2])

    # تكبير حجم الدوائر (markers)
    fig.update_traces(marker=dict(size=15))  # تحديد حجم الدوائر، يمكنك تغيير الرقم 15 للحجم المطلوب

    return fig

