import dash
from dash import Input, Output, callback
import plotly.express as px
import pandas as pd

import logging.config

from src.main.python.application.html.dashboard_html import get_dashboard_layout, Page
from src.main.python.application.data.data_loader import crash_data

logger = logging.getLogger('ml dashboard')
dash.register_page(__name__, path='/dashboard/machine-learning')
layout = get_dashboard_layout(Page.MACHINE_LEARNING)


# Callback 4: Parallel Coordinates Plot
@callback(
    Output('parallel-coords-plot', 'figure'),
    [Input('parallel-coords-columns', 'value')]
)
def update_parallel_coordinates(selected_columns):
    if not selected_columns or len(selected_columns) < 2:
        return {}  # Return an empty figure if less than 2 columns are selected

    # Create Parallel Coordinates Plot using Plotly
    fig = px.parallel_coordinates(
        crash_data.df[selected_columns],
        color='Unsicherheits-Score',  # Assuming 'Unsicherheits-Score' for coloring
        color_continuous_scale=px.colors.diverging.Tealrose,
        labels={col: col for col in selected_columns},
        title="Parallel Coordinates Plot der gewählten Spalten"
    )
    return fig


# Callback 5: Confusion Matrix Heatmap for 'Unfallklasse Wahr' vs 'Unfallklasse Bestimmt'
@callback(
    Output('confusion-matrix-heatmap', 'figure'),  # الإخراج لرسم heatmap
    [Input('confusion-matrix-heatmap', 'id')]  # مجرد مدخل وهمي لتشغيل callback
)
def update_confusion_matrix(_):
    # إنشاء مصفوفة الارتباك بين 'Unfallklasse Wahr' و 'Unfallklasse Bestimmt'
    confusion_matrix = pd.crosstab(crash_data.df['Unfallklasse Wahr'], crash_data.df['Unfallklasse Bestimmt'])

    # إنشاء خريطة حرارية باستخدام Plotly Express
    fig = px.imshow(confusion_matrix,
                    labels=dict(x="Unfallklasse Bestimmt", y="Unfallklasse Wahr", color="Anzahl"),
                    title="Confusion Matrix zwischen 'Unfallklasse Wahr' und 'Unfallklasse Bestimmt'",
                    color_continuous_scale="Blues")

    # تخصيص المحور العمودي لعرض 0 و 1 و 2 فقط بدون تغيير النصوص
    fig.update_yaxes(
        tickmode='array',  # تحديد طريقة عرض العلامات
        tickvals=[0, 1, 2],  # القيم التي تريد عرضها على المحور العمودي
        ticktext=['0', '1', '2']  # النص الذي سيظهر بجانب القيم
    )

    # إضافة النصوص التوضيحية الجانبية كتعليقات (annotations) مع تقريبها إلى اليسار
    fig.update_layout(
        annotations=[
            dict(
                x=1.0,  # الموضع الأفقي للنص (اقرب الى اليسار)
                y=0.85,  # الموضع العمودي للنص
                xref='paper', yref='paper',  # استخدام الإحداثيات النسبية للرسم
                text="0 = Unfall mit Getöteten",  # النص التوضيحي
                showarrow=False,  # بدون سهم
                font=dict(size=12)  # حجم الخط
            ),
            dict(
                x=1.0,  # اقرب الى اليسار
                y=0.5,
                xref='paper', yref='paper',
                text="1 = Unfall mit Schwerverletzten",
                showarrow=False,
                font=dict(size=12)
            ),
            dict(
                x=1.0,  # اقرب الى اليسار
                y=0.15,
                xref='paper', yref='paper',
                text="2 = Unfall mit Leichtverletzten",
                showarrow=False,
                font=dict(size=12)
            )
        ]
    )

    return fig
