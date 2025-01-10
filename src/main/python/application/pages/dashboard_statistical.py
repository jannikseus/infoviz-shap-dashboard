import dash
from dash import Input, Output, callback
import plotly.express as px
import logging.config

from src.main.python.application.html.dashboard_html import get_dashboard_layout, Page
from src.main.python.application.data.data_loader import crash_data, COLOR_MAPPING

logger = logging.getLogger('statistics dashboard')
dash.register_page(__name__, path='/dashboard/statistical')
layout = get_dashboard_layout(Page.STATISTICAL_ANALYSIS)


@callback(
    Output('heatmap', 'figure'),
    [Input('unfalltyp-filter', 'value'),
     Input('vehicle-type-filter', 'value'),
     Input('date-range-picker', 'start_date'),
     Input('date-range-picker', 'end_date')]
)
def update_heatmap(selected_types, selected_vehicle_types, start_date, end_date):
    # Daten nach Zeitraum filtern
    filtered_data = crash_data.df[(crash_data.df['Datum'] >= start_date) & (crash_data.df['Datum'] <= end_date)]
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
        size_max=20,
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
        color_discrete_map=COLOR_MAPPING  # Apply color mapping for consistent colors
    )

    # Center map and adjust layout
    fig.update_layout(
        mapbox=dict(
            center=dict(lat=filtered_data['Latitude'].mean(), 
                        lon=filtered_data['Longitude'].mean()),  # Dynamically center map
            zoom=10
        ),
        legend=dict(
            title="Unfalltypen",
            x=1.02,               # Position legend outside map (right)
            y=0.5,                # Center legend vertically
            bgcolor='rgba(255,255,255,0.7)',
            bordercolor="Black",
            borderwidth=1
        ),
        width=1000,              # Increase width to create space for legend
        height=700,              # Adjust height as needed
        margin=dict(l=20, r=150, t=40, b=20),  # Increase right margin for legend
    )

    return fig


@callback(
    Output('pie-chart', 'figure'),
    [Input('heatmap', 'selectedData'),
     Input('unfalltyp-filter', 'value'),
     Input('vehicle-type-filter', 'value'),
     Input('date-range-picker', 'start_date'),
     Input('date-range-picker', 'end_date')]
)
def update_pie_chart(selectedData, selected_types, selected_vehicle_types, start_date, end_date):
    # Filter the crash_data.df based on date range
    filtered_data = crash_data.df[(crash_data.df['Datum'] >= start_date) & (crash_data.df['Datum'] <= end_date)]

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
            color_discrete_map=COLOR_MAPPING
        )
        return fig

    # Extract latitude and longitude of selected points
    selected_points = selectedData['points']
    selected_lats = [point['lat'] for point in selected_points]
    selected_lons = [point['lon'] for point in selected_points]

    # Filter the crash_data.df to include only the selected points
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
        color_discrete_map=COLOR_MAPPING  # Apply the same color mapping for consistency
    )

    return fig


# 1. Line Chart: Accidents by Hour
@callback(
    Output('line-chart-hourly', 'figure'),
    [Input('day-type-dropdown', 'value')]
)
def update_line_chart_hourly(day_type):
    if day_type in [0, 1]:
        # Filter the crash_data.df for a single type of day
        filtered_data = crash_data.df[crash_data.df['TagKategorie'] == day_type]
        hourly_data = filtered_data.groupby('Stunde').size().reset_index(name='counts')
        title = "Unfälle pro Stunde: Feiertag" if day_type == 0 else "Unfälle pro Stunde: Werktag"
        fig = px.line(hourly_data, x='Stunde', y='counts', title=title)
    elif day_type == 2:
        # Filter the crash_data.df for both types (Werktag & Feiertag)
        filtered_data = crash_data.df[crash_data.df['TagKategorie'].isin([0, 1])]
        hourly_data = filtered_data.groupby(['TagKategorie', 'Stunde']).size().reset_index(name='counts')

        # Map 0 and 1 to descriptive names
        hourly_data['TagKategorie'] = hourly_data['TagKategorie'].map({0: 'Feiertag', 1: 'Werktag'})

        fig = px.line(
            hourly_data,
            x='Stunde',
            y='counts',
            color='TagKategorie',
            title="Unfälle pro Stunde: Feiertag vs. Werktag",   
            labels={"TagKategorie": "Tagkategorie"}
        )
        fig.update_traces(mode='lines+markers')  # Optional for clearer visualization
    return fig




# Callback 2: Pie Chart for Accident Types by Weekday (monthly/year filter)
@callback(
    Output('pie-chart-weekly', 'figure'),
    [Input('year-month-dropdown', 'value')]
)
def update_pie_chart_weekly(selected_year_month):
    # إذا تم اختيار "All"، استخدم جميع البيانات
    if selected_year_month == 'All':
        filtered_data = crash_data.df  # استخدام كل البيانات بدون تصفية
    else:
        # تقسيم السنة والشهر من القيمة المختارة
        selected_year, selected_month = map(int, selected_year_month.split('-'))
        filtered_data = crash_data.df[(crash_data.df['Jahr'] == selected_year) & (crash_data.df['Monat'] == selected_month)]

    # تجميع الحوادث حسب الأيام (Feiertag أو Werktag)
    accidents_by_day = filtered_data.groupby('TagKategorie').size().reset_index(name='counts')
    accidents_by_day['TagKategorie'] = accidents_by_day['TagKategorie'].map({0: 'Feiertag', 1: 'Werktag'})

    # إنشاء المخطط الدائري
    fig = px.pie(
        accidents_by_day,
        values='counts',
        hole=0.3,
        names='TagKategorie',
        title=f"Unfälle nach Wochentagen im {selected_year_month}" if selected_year_month != 'All' else "Unfälle nach Wochentagen für alle Jahre"
    )

    # تخصيص الألوان
    fig.update_traces(
        # marker=dict(colors=['blue', 'red']),
        showlegend=True
    )

    return fig


# Callback 3: Heatmap for Accidents by Hour and Type
@callback(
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
    heatmap_data = crash_data.df.groupby(['Stunde', 'Unfallart']).size().reset_index(name='counts')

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


# Callback 6: Bar Chart for Accidents by Type per Month with Year filter
@callback(
    Output('bar-chart-type-monthly', 'figure'),
    [Input('year-dropdown-type', 'value')]
)
def update_bar_chart_type_monthly(selected_year):
    # التحقق من القيمة المختارة
    if selected_year == 'All':
        type_monthly_data = crash_data.df.copy()  # استخدام كل البيانات بدون تصفية
    else:
        type_monthly_data = crash_data.df[crash_data.df['Jahr'] == selected_year]  # تصفية البيانات بناءً على السنة المحددة

    # حساب عدد الحوادث لكل شهر حسب نوع الحادث
    type_monthly_data = type_monthly_data.groupby(['Monat', 'Unfalltyp']).size().reset_index(name='counts')

    # قاموس لتعيين الأرقام إلى أسماء أنواع الحوادث
    unfalltyp_mapping = {
        1: 'Fahrunfall',
        2: 'Abbiegeunfall',
        3: 'Einbiegen / Kreuzen-Unfall',
        4: 'Überschreiten-Unfall',
        5: 'Unfall durch ruhenden Verkehr',
        6: 'Unfall im Längsverkehr',
        7: 'sonstiger Unfall'
    }

    # إضافة عمود جديد يحتوي على النص المطلوب لعرضه عند hover
    type_monthly_data['Unfalltyp_text'] = type_monthly_data['Unfalltyp'].map(
        lambda x: f"{x} - {unfalltyp_mapping.get(x, 'Unbekannt')}")

    # تحويل "Unfalltyp" إلى نص لتجنب أي ترتيب ضمني للفئات
    type_monthly_data['Unfalltyp'] = type_monthly_data['Unfalltyp'].map(unfalltyp_mapping)

    # إنشاء الرسم البياني
    fig = px.bar(
        type_monthly_data,
        x='Monat',
        y='counts',
        color='Unfalltyp',  # الألوان التصنيفية تلقائية بناءً على أسماء الأنواع
        title=f"Unfälle pro Monat nach Unfalltyp im Jahr {selected_year}" if selected_year != 'All' else "Unfälle pro Monat nach Unfalltyp für alle Jahre",
        barmode='stack'  # Stacked Bar Chart
    )

    # تخصيص النصوص التي تظهر عند التمرير
    fig.update_traces(
        hovertemplate="<b>Monat:</b> %{x}<br><b>Anzahl der Unfälle:</b> %{y}<br><b>Unfalltyp:</b> %{customdata}<extra></extra>",
        customdata=type_monthly_data['Unfalltyp_text']
    )

    return fig



# 77. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
# 7. Pie Chart: Distribution of Accidents by Unfallklasse Bestimmt with Year and Month filter
# @callback(
#     Output('pie-chart-unfallklasse', 'figure'),
#     [Input('year-dropdown-severity', 'value'),
#      Input('month-dropdown-severity', 'value'),
#      Input('unfallklasse-dropdown', 'value')]  # إضافة الفلتر الجديد
# )
# def update_pie_chart_unfallklasse(selected_year, selected_month, selected_unfallklasse):
#     # تصفية البيانات بناءً على السنة والشهر وUnfallklasse Bestimmt المحددة
#     unfallklasse_data = crash_data.df.copy()
#
#     if selected_year != 'All':
#         unfallklasse_data = unfallklasse_data[unfallklasse_data['Jahr'] == selected_year]
#
#     if selected_month != 'All':
#         unfallklasse_data = unfallklasse_data[unfallklasse_data['Monat'] == selected_month]
#
#     if selected_unfallklasse != 'All':
#         unfallklasse_data = unfallklasse_data[unfallklasse_data['Unfallklasse Bestimmt'] == selected_unfallklasse]
#
#     # عد القيم حسب "Unfallklasse Bestimmt"
#     unfallklasse_data = unfallklasse_data['Unfallklasse Bestimmt'].value_counts().reset_index()
#     unfallklasse_data.columns = ['Unfallklasse', 'Count']
#
#     # قاموس يربط الأرقام بالنصوص الخاصة بـ "Unfallklasse Bestimmt"
#     unfallklasse_labels = {
#         1: "Fahrunfall",
#         2: "Abbiegeunfall",
#         3: "Einbiegen / Kreuzen-Unfall",
#         4: "Überschreiten-Unfall",
#         5: "Unfall durch ruhenden Verkehr",
#         6: "Unfall im Längsverkehr",
#         7: "Sonstiger Unfall"
#     }
#
#     # استبدال الأرقام بالنصوص
#     unfallklasse_data['Unfallklasse'] = unfallklasse_data['Unfallklasse'].map(unfallklasse_labels)
#
#     # إنشاء الرسم البياني
#     fig = px.pie(
#         unfallklasse_data,
#         names='Unfallklasse',
#         values='Count',
#         title=f"Verteilung der Unfallklasse Bestimmt im Monat {selected_month} und Jahr {selected_year}"
#     )
#
#     # تخصيص المظهر ومحتوى الـ hover
#     fig.update_traces(
#         textinfo="percent+label",
#         marker=dict(colors=['blue', 'orange', 'red', 'green', 'purple', 'pink', 'yellow']),
#         showlegend=True,
#         hovertemplate="<b>%{label}</b>: %{percent} <br> Anzahl: %{value}"
#     )
#
#     return fig


# 7. Pie Chart: Distribution of Accidents by Severity with Year and Month filter
@callback(
    Output('pie-chart-severity', 'figure'),
    [Input('year-dropdown-severity', 'value'),
     Input('month-dropdown-severity', 'value')]
)
def update_pie_chart_severity(selected_year, selected_month):
    # تصفية البيانات بناءً على السنة والشهر المحددين
    severity_data = crash_data.df.copy()

    if selected_year != 'All':
        severity_data = severity_data[severity_data['Jahr'] == selected_year]

    if selected_month != 'All':
        severity_data = severity_data[severity_data['Monat'] == selected_month]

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
        hole=0.3,
        values='Count',
        title=f"Verteilung der Unfallschwere im Monat {selected_month} und Jahr {selected_year}"
    )

    # تخصيص المظهر ومحتوى الـ hover
    fig.update_traces(
        textinfo="percent+label",
        # marker=dict(colors=['blue', 'orange', 'red']),
        showlegend=True,
        hovertemplate="<b>%{label}</b>: %{percent} <br> Anzahl: %{value}"
    )

    return fig


# Callback 8: Bar Chart for Vehicle Type per Month with Year filter
@callback(
    Output('bar-chart-vehicle-monthly', 'figure'),
    [Input('year-dropdown', 'value')]
)
def update_bar_chart_vehicle_monthly(selected_year):
    vehicle_columns = ['IstPKW', 'IstRad', 'IstKrad', 'IstFuss', 'IstSonstig']

    # التحقق إذا كانت السنة المختارة هي "all"
    if selected_year == 'all':
        filtered_data = crash_data.df.copy()  # استخدام جميع البيانات إذا كانت السنة "all"
    else:
        filtered_data = crash_data.df[crash_data.df['Jahr'] == selected_year]

    # تجميع البيانات بناءً على الشهر
    monthly_data = filtered_data.groupby('Monat')[vehicle_columns].sum().reset_index()

    # إنشاء المخطط العمودي
    fig = px.bar(
        monthly_data,
        x='Monat',
        y=vehicle_columns,
        title=f"Unfälle pro Monat nach Fahrzeugtyp im Jahr {selected_year}" if selected_year != 'all' else "Unfälle pro Monat nach Fahrzeugtyp (Alle Jahre)",
        labels={'value': 'Anzahl der Unfälle', 'variable': 'Fahrzeugtyp'},
        barmode='group'
    )

    return fig



# Callback 9: Pie Chart for Accident Types by Year (monthly)
@callback(
    Output('pie-chart-monthly', 'figure'),
    [Input('year-dropdown-monthly', 'value')]
)
def update_pie_chart_monthly(selected_year):
    # تصفية البيانات بناءً على السنة المختارة أو جميع السنوات إذا كانت "all"
    if selected_year == 'all':
        monthly_data = crash_data.df.copy()  # استخدام جميع البيانات إذا كانت السنة "all"
    else:
        monthly_data = crash_data.df[crash_data.df['Jahr'] == selected_year]

    # التحقق من وجود بيانات بعد التصفية
    if monthly_data.empty:
        # إرجاع مخطط فارغ إذا لم تكن هناك بيانات
        return {
            "crash_data.df": [],
            "layout": {
                "title": "Keine Daten verfügbar"
            }
        }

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

    # استبدال القيم الرقمية بالنصوص التوضيحية
    monthly_data['Unfallart'] = monthly_data['Unfallart'].map(accident_type_mapping)

    # حساب أنواع الحوادث
    accident_types = monthly_data['Unfallart'].value_counts().reset_index()
    accident_types.columns = ['Accident Type', 'Count']

    # التحقق مما إذا كان هناك أي حوادث
    if accident_types.empty:
        return {
            "crash_data.df": [],
            "layout": {
                "title": "Keine Unfallarten verfügbar"
            }
        }

    # إنشاء المخطط الدائري
    fig = px.pie(
        accident_types,
        names='Accident Type',
        hole=0.2,
        values='Count',
        title=f"Unfallarten im Jahr {selected_year}" if selected_year != 'all' else "Unfallarten in allen Jahren"
    )

    return fig



# 10. Scatter Plot: Correlation between Lighting, Road Conditions, and Accident Type..
@callback(
    Output('scatter-speed-accidents', 'figure'),
    [Input('year-dropdown-speed', 'value'),
     Input('month-dropdown-speed', 'value')]
)
def update_scatter_speed_accidents(selected_year, selected_month):
    # تصفية البيانات بناءً على السنة والشهر المختارين
    filtered_data = crash_data.df.copy()

    if selected_year != 'all':
        filtered_data = filtered_data[filtered_data['Jahr'] == selected_year]

    if selected_month != 'all':
        filtered_data = filtered_data[filtered_data['Monat'] == selected_month]

    # تصفية البيانات بناءً على قيم Lichtverhältnisse و Straßenverhältnisse (0, 1, 2)
    filtered_data = filtered_data[(filtered_data['Lichtverhältnisse'].isin([0, 1, 2])) &
                                  (filtered_data['Straßenverhältnisse'].isin([0, 1, 2]))]

    # قاموس لتحويل القيم الرقمية إلى النصوص المقابلة
    unfalltyp_dict = {
        1: 'Fahrunfall',
        2: 'Abbiegeunfall',
        3: 'Einbiegen / Kreuzen-Unfall',
        4: 'Überschreiten-Unfall',
        5: 'Unfall durch ruhenden Verkehr',
        6: 'Unfall im Längsverkehr',
        7: 'sonstiger Unfall'
    }

    lichtverhältnisse_dict = {
        0: 'Tageslicht',
        1: 'Dämmerung',
        2: 'Dunkelheit'
    }

    straßenverhältnisse_dict = {
        0: 'trocken',
        1: 'nass/feucht/schlüpfrig',
        2: 'winterglatt'
    }

    # تحويل القيم الرقمية إلى نصوص باستخدام map
    filtered_data['Unfalltyp_text'] = filtered_data['Unfalltyp'].map(unfalltyp_dict)
    filtered_data['Lichtverhältnisse_text'] = filtered_data['Lichtverhältnisse'].map(lichtverhältnisse_dict)
    filtered_data['Straßenverhältnisse_text'] = filtered_data['Straßenverhältnisse'].map(straßenverhältnisse_dict)

    # إنشاء المخطط المبعثر
    fig = px.scatter(
        filtered_data,
        x='Lichtverhältnisse',
        y='Straßenverhältnisse',
        color='Unfalltyp_text',  # استخدام النصوص الملونة بدلًا من الأرقام
        title="Korrelation zwischen Lichtverhältnissen, Straßenverhältnissen und Unfalltyp",
        labels={
            'Lichtverhältnisse': 'Lichtverhältnisse',
            'Straßenverhältnisse': 'Straßenverhältnisse'
        },
        hover_data={
            'Unfalltyp_text': True,  # عرض النص الخاص بنوع الحادثة
            'Lichtverhältnisse_text': True,  # عرض النص الخاص بظروف الإضاءة
            'Straßenverhältnisse_text': True,  # عرض النص الخاص بظروف الطريق
            'Unfalltyp': False,  # إخفاء القيم الرقمية
            'Lichtverhältnisse': False,
            'Straßenverhältnisse': False
        }
    )

    # ضبط المحاور لعرض القيم النصية (بدلًا من 0, 1, 2)
    fig.update_xaxes(tickvals=[0, 1, 2], ticktext=['Tageslicht', 'Dämmerung', 'Dunkelheit'])
    fig.update_yaxes(tickvals=[0, 1, 2], ticktext=['trocken', 'nass/feucht/schlüpfrig', 'winterglatt'])

    # تكبير حجم الدوائر (markers)
    fig.update_traces(marker=dict(size=15))

    return fig


# Callback 11: Bar Chart for Distribution of Accidents by Street Name with Year, Month, and Severity filters
@callback(
    Output('bar-chart-street', 'figure'),
    [Input('year-dropdown-street', 'value'),
     Input('month-dropdown-street', 'value'),
     Input('severity-dropdown-street', 'value')]
)
def update_bar_chart_street(selected_year, selected_month, selected_severity):
    # فلترة البيانات بناءً على السنة والشهر ودرجة الخطورة
    filtered_data = crash_data.df.copy()

    # إذا كانت "All" غير محددة، قم بتطبيق الفلترة
    if selected_year != 'All':
        filtered_data = filtered_data[filtered_data['Jahr'] == selected_year]

    if selected_month != 'All':
        filtered_data = filtered_data[filtered_data['Monat'] == selected_month]

    filtered_data = filtered_data[filtered_data['Unfallklasse Wahr'] == selected_severity]

    # تجميع البيانات حسب "Stadtteil" (اسم الشارع أو المنطقة) وحساب عدد الحوادث
    street_data = filtered_data['Stadtteil'].value_counts().reset_index(name='counts')
    street_data.columns = ['Stadtteil', 'counts']

    # إنشاء الرسم البياني
    fig = px.bar(
        street_data,
        x='Stadtteil',
        y='counts',
        title=f"Verteilung der Unfälle nach Stadtteil ({selected_month}/{selected_year}) - Schweregrad {selected_severity}",
        labels={'counts': 'Anzahl der Unfälle', 'Stadtteil': 'Stadtteil'}
    )

    return fig


# Callback12: Bar Chart for Unfallarten (Accident Types) per Month and Year instead of pie chart 9
@callback(
    Output('bar-chart-unfallarten', 'figure'),
    [Input('year-dropdown-unfallarten', 'value'),
     Input('month-dropdown-unfallarten', 'value')]
)
def update_bar_chart_unfallarten(selected_year, selected_month):
    # تصفية البيانات بناءً على السنة والشهر المحددين مع دعم "All"
    filtered_data = crash_data.df.copy()

    if selected_year != 'All':
        filtered_data = filtered_data[filtered_data['Jahr'] == selected_year]

    if selected_month != 'All':
        filtered_data = filtered_data[filtered_data['Monat'] == selected_month]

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

    # استبدال القيم الرقمية بالنصوص التوضيحية
    filtered_data['Unfallart'] = filtered_data['Unfallart'].map(accident_type_mapping)

    # حساب عدد الحوادث لكل نوع حادث
    accident_counts = filtered_data['Unfallart'].value_counts().reset_index()
    accident_counts.columns = ['Accident Type', 'Count']

    # إنشاء Bar Chart
    fig = px.bar(
        accident_counts,
        x='Count',  # عرض عدد الحوادث على المحور X
        y='Accident Type',  # عرض أنواع الحوادث على المحور Y
        orientation='h',  # جعل الأعمدة أفقية
        title=f"Unfallarten im Monat {selected_month} und Jahr {selected_year}" if selected_year != 'All' and selected_month != 'All' else "Unfallarten für alle Jahre und Monate",
        color='Accident Type',  # إضافة ألوان لكل فئة
        color_discrete_sequence=px.colors.qualitative.Set3  # تخصيص الألوان
    )

    # تخصيص الـ hover ليظهر مزيد من التفاصيل عند التمرير
    fig.update_traces(
        hovertemplate="<b>%{y}</b><br>Anzahl der Unfälle: %{x}<extra></extra>"
    )

    # ضبط المحاور والتنسيق
    fig.update_layout(
        yaxis=dict(tickmode='linear'),
        xaxis_title="Anzahl der Unfälle",
        yaxis_title="Unfallart",
        showlegend=False
    )

    return fig


