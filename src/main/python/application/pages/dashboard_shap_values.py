import dash
from dash import Input, Output, callback

import logging.config
import plotly.graph_objects as go

from src.main.python.application.html.dashboard_html import get_dashboard_layout, Page
from src.main.python.application.data.data_loader import shap_data

logger = logging.getLogger('shap dashboard')
dash.register_page(__name__, path='/dashboard/shap-analysis')
layout = get_dashboard_layout(Page.SHAP_ANALYSIS)


@callback(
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
    row = shap_data.iloc[sample_index]
    shap_values = [row[f"SHAP_{target_class}_{col}"] for col in selected_features]
    base_value = row[target_class]

    # Compute cumulative values for SHAP waterfall (base + incremental changes)
    cumulative_values = [base_value]
    for value in shap_values:
        cumulative_values.append(cumulative_values[-1] + value)

    # Create the figure
    fig = go.Figure()

    # Add house-shaped bars for each SHAP value
    enumeration = enumerate(zip(shap_values, cumulative_values[:-1]))
    for i, (shap_value, base) in enumeration:
        end = base + shap_value  # End of the bar
        color = "green" if shap_value > 0 else "red"  # Color based on direction
        height = abs(end - base) / 5  # Triangle height = 20% of the bar's height

        # Rectangle (base of the house)
        bar_width = 0.48
        fig.add_shape(
            type="rect",
            x0=i - bar_width,  # Rectangle left
            x1=i + bar_width,  # Rectangle right
            y0=min(base, end),  # Rectangle bottom (smallest y-value)
            y1=max(base, end),  # Rectangle top (largest y-value)
            fillcolor=color,
            line=dict(color=color),
            layer='between'
        )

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

    # Add cumulative value points as text annotations
    fig.add_trace(go.Scatter(
        x=list(range(len(shap_values) + 1)),
        y=cumulative_values,
        mode="markers+text",
        text=[f"{val:.2f}" for val in cumulative_values],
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
