import dash
import numpy as np
import pandas as pd
from dash import callback

import logging.config
import plotly.graph_objects as go
import plotly.express as px

from src.main.python.application.data.data_loader import  attributes
from src.main.python.application.data.data_loader import get_shap_column_names, data
from src.main.python.application.html.dashboard_html import get_dashboard_layout, Page

logger = logging.getLogger('shap dashboard')
dash.register_page(__name__, path='/dashboard/shap-analysis')
layout = get_dashboard_layout(Page.SHAP_ANALYSIS)

from dash import Input, Output

@callback(
    Output('shap-waterfall', 'figure'),
    [Input('sample-index-dropdown', 'value'),
     Input('shap-target-radio-items', 'value'),
     Input('feature-dropdown', 'value')]
)
def update_shap_waterfall(sample_index, target_class, selected_features):
    """
    Callback to update the SHAP waterfall plot based on the selected sample and filtered features.
    """
    if sample_index is None or selected_features is None:
        return go.Figure()

    names_with_base = get_shap_column_names(shap_class=target_class, include_base=True)
    filtered_data = data[names_with_base].copy()

    row = filtered_data.iloc[sample_index]
    base_value = row[f"Base-Value Klasse {target_class}"]
    target_shap_values = [
        row[f"SHAP_{target_class}_{col}"] for col in selected_features
        if f"SHAP_{target_class}_{col}" in names_with_base
    ]
    cumulative_values = [base_value]

    fig = go.Figure()

    for i, (shap_value, feature) in enumerate(zip(target_shap_values, selected_features)):
        base = cumulative_values[i]  # Cumulative base before current shap_value
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        bar_width = 0.48

        fig.add_trace(go.Scatter(
            x=[i - bar_width, i + bar_width, i + bar_width, i - bar_width, i - bar_width],
            # X coordinates for the rectangle
            y=[min(base, end), min(base, end), max(base, end), max(base, end), min(base, end)],
            # Y coordinates for the rectangle
            fill="toself",  # Fill the area inside the rectangle
            fillcolor=color,  # Rectangle fill color
            line=dict(color=color),  # Rectangle border color
            mode="lines",  # Draw as lines (closed loop)
            showlegend=False  # No need to display legend for each bar
        ))

        # Triangle (roof of the house)
        fig.add_trace(go.Scatter(
            x=[i - bar_width, i, i + bar_width],  # Triangle points: left, tip, right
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
        cumulative_values.append(cumulative_values[-1] + shap_value)

    text_labels = []
    for j in range(1, len(cumulative_values)):
        # The current cumulative value
        cumulative = cumulative_values[j]

        # The value added at the current step (difference with the previous cumulative value)
        increment = cumulative_values[j] - cumulative_values[j - 1]

        # Format the text as "current cumulative (+increment)"
        text_labels.append(f"{cumulative:.2f} ({increment:+.2f})")

    # Add cumulative value points as text annotations
    fig.add_trace(go.Scatter(
        x=list(range(len(target_shap_values) + 1)),
        y=cumulative_values,
        mode="markers+text",
        text=text_labels,
        textposition="top center",
        textfont={'shadow': 'auto'},
        marker=dict(size=1, color='rgba(0,0,0,0)'),  # Make the markers invisible
        showlegend=False
    ))

    # Update layout for readability
    fig.update_layout(
        title=f"SHAP Wasserfall Plot für Reihe {sample_index} und Zielklasse {target_class}",
        xaxis=dict(
            title="Features",
            tickvals=list(range(len(selected_features))),
            ticktext=selected_features
        ),
        yaxis=dict(title="SHAP-Value Contribution zur Prediction"),
        showlegend=False,
    )

    return fig


@callback(
    Output("shap-summary-plot", "figure"),
    [Input("shap-target-radio-items", "value")]
)
def update_shap_summary_plot(target_class):
    """
    Callback to update the SHAP summary plot for the selected class.
    """
    columns = get_shap_column_names(shap_class=target_class, include_base=False)
    shap_values = data[columns].values
    shap_df = pd.DataFrame(shap_values, columns=attributes)
    shap_df_long = shap_df.melt(var_name="Feature", value_name="SHAP Value")
    feature_values = data[attributes].values.flatten(order='C')
    shap_df_long['Feature Value'] = feature_values[:len(shap_df_long)]

    fig = px.strip(
        shap_df_long,
        x="SHAP Value",
        y="Feature",
        color="Feature Value",
        color_discrete_sequence=px.colors.diverging.RdBu,  # Correctly specifies color scale
        title=f"SHAP Summary Plot for Class {target_class}",
        orientation="h"
    )
    fig.update_layout(height=600, xaxis_title="SHAP Value", yaxis_title="Feature")

    return fig
