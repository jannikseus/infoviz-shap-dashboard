import dash
import pandas as pd
from dash import callback

import logging.config
import plotly.graph_objects as go
import plotly.express as px

from src.main.python.application.data.data_loader import FEATURES
from src.main.python.application.data.data_loader import get_shap_column_names, crash_data
from src.main.python.application.html.dashboard_html import get_dashboard_layout, Page

logger = logging.getLogger('shap dashboard')
dash.register_page(__name__, path='/dashboard/shap')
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

    names_with_base = get_shap_column_names(data=crash_data.df, shap_class=target_class, include_base=True)
    filtered_data = crash_data.df[names_with_base].copy()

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
    columns = get_shap_column_names(data=crash_data.df, shap_class=target_class, include_base=False)
    shap_values = crash_data.df[columns].values
    shap_df = pd.DataFrame(shap_values, columns=FEATURES)
    shap_df_long = shap_df.melt(var_name="Feature", value_name="SHAP Value")
    feature_values = crash_data.df[FEATURES].values.flatten(order='C')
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

@callback(
    Output('shap-force-plot', 'figure'),
    [Input('shap-target-radio-items', 'value'),  # Target class
     Input('sample-index-dropdown', 'value')]  # Selected sample index
)
def update_shap_force_plot(target_class, sample_index):
    """
    Generate a SHAP force plot for the selected class and sample index.
    Args:
        target_class (int): The selected target class (0, 1, 2).
        sample_index (int): The index of the sample to visualize.
    Returns:
        plotly.graph_objects.Figure: A force plot visualizing SHAP values for a single prediction.
    """
    if sample_index is None:
        return go.Figure()

    # Extract relevant SHAP values for the target class
    shap_columns = [f"SHAP_{target_class}_{attr}" for attr in FEATURES]
    shap_values = crash_data.df.iloc[sample_index][shap_columns].values
    feature_values = crash_data.df.iloc[sample_index][FEATURES].values
    base_value = crash_data.df.iloc[sample_index][f"Base-Value Klasse {target_class}"]
    predicted_value = base_value + shap_values.sum()

    # Prepare force plot crash_data.df
    contribution_df = pd.DataFrame({
        'Feature': FEATURES,
        'SHAP Value': shap_values,
        'Feature Value': feature_values
    })

    # Sort features by absolute SHAP value (optional, for better visualization)
    contribution_df = contribution_df.sort_values(by='SHAP Value', key=abs, ascending=False)

    # Create horizontal bar chart (positive vs negative contributions)
    fig = go.Figure()

    # Add contributions (positive in green, negative in red)
    fig.add_trace(go.Bar(
        x=contribution_df['SHAP Value'],
        y=contribution_df['Feature'],
        orientation='h',
        marker_color=contribution_df['SHAP Value'].apply(lambda x: 'green' if x > 0 else 'red'),
        text=contribution_df['Feature Value'],  # Annotate with feature values
        textposition='auto',
        hoverinfo="y+x+text",
    ))

    # Add reference line for base value
    fig.add_shape(
        type="line",
        x0=0,
        x1=0,
        y0=-1,  # Start above bars
        y1=len(contribution_df['Feature']),
        line=dict(color='black', dash='dot')
    )

    # Update layout
    fig.update_layout(
        title=f"SHAP Force Plot for Sample {sample_index}, Class {target_class}",
        xaxis=dict(title="SHAP Value Contribution to Prediction"),
        yaxis=dict(title="Feature"),
        showlegend=False,
        height=600
    )

    return fig

@callback(
    Output('shap-dependence-plot', 'figure'),
    [Input('shap-target-radio-items', 'value'),  # Target class
     Input('feature-selector', 'value'),         # Selected feature
     Input('interaction-selector', 'value')]    # Feature to color by (interaction)
)
def update_shap_dependence_plot(target_class, selected_feature, interaction_feature):
    """
    Generate a SHAP dependence plot for the selected target class and feature.
    Args:
        target_class (int): The selected target class (0, 1, 2).
        selected_feature (str): The selected feature for the x-axis.
        interaction_feature (str): The feature for coloring points.
    Returns:
        plotly.graph_objects.Figure: A dependence plot visualizing SHAP values for a feature.
    """
    if selected_feature is None or target_class is None:
        return px.scatter(title="Select a feature to generate the dependence plot.")

    # Extract SHAP values and feature crash_data.df
    shap_column = f"SHAP_{target_class}_{selected_feature}"
    shap_values = crash_data.df[shap_column]
    feature_values = crash_data.df[selected_feature]

    # Prepare hover crash_data.df and optional interaction
    hover_data = {f"{selected_feature} Value": feature_values}
    if interaction_feature is not None:
        interaction_values = crash_data.df[interaction_feature]
        hover_data[f"{interaction_feature} Value"] = interaction_values
    else:
        interaction_values = None

    # Create the scatter plot
    fig = px.scatter(
        x=feature_values,
        y=shap_values,
        color=interaction_values,
        labels={"x": selected_feature, "y": "SHAP Value"},
        title=f"SHAP Dependence Plot ({selected_feature})",
        color_continuous_scale="Viridis",
        hover_data=hover_data,
        category_orders={selected_feature: [0, 1]},  # Treat x-axis as discrete values
    )

    # Update layout
    fig.update_layout(
        xaxis=dict(title=f"{selected_feature} Value",         type="category",
        tickmode="array",
        tickvals=[0, 1],
        ticktext=["0", "1"]),  # Optionally map to meaningful labels),
        yaxis=dict(title="SHAP Value"),
        height=600
    )

    return fig

@callback(
    Output('shap-heatmap-plot', 'figure'),
    Input('shap-target-radio-items', 'value')
)
def update_shap_heatmap(target_class):
    """
    Update the SHAP Heatmap for the selected target class.
    Args:
        target_class (int): Selected target class (0, 1, or 2).
    Returns:
        plotly.graph_objects.Figure: A heatmap visualizing SHAP values.
    """
    # Filter SHAP values for the selected class
    shap_columns = [f"SHAP_{target_class}_{attr}" for attr in FEATURES]
    shap_values = crash_data.df[shap_columns]

    # Rename columns for clarity in the heatmap
    shap_values.columns = FEATURES

    # Create heatmap using Plotly Express
    fig = px.imshow(
        shap_values.T,  # Transpose for features on y-axis and samples on x-axis
        color_continuous_scale='RdBu_r',  # Diverging colors for positive/negative SHAP values
        aspect='auto',  # Adjust aspect ratio to fill space
        labels={"x": "Samples", "y": "Features", "color": "SHAP Value"},
        title=f"SHAP Heatmap for Class {target_class}"
    )
    fig.update_layout(
        height=600,  # Height for readability
        xaxis_title="Sample Index",
        yaxis_title="Feature"
    )

    return fig


@callback(
    Output('shap-avg-plot', 'figure'),
    Input('shap-target-radio-items', 'value')
)
def update_shap_bar_plot(target_class):
    """
    Update the SHAP Bar Plot for the selected target class.
    Args:
        target_class (int): Selected target class (0, 1, or 2).
    Returns:
        plotly.graph_objects.Figure: A bar plot visualizing SHAP values' feature importance.
    """
    # Filter SHAP values for the selected class
    shap_columns = [f"SHAP_{target_class}_{attr}" for attr in FEATURES]
    shap_values = crash_data.df[shap_columns].copy()
    shap_values.columns = FEATURES

    # Calculate mean absolute SHAP values for each feature
    mean_abs_shap = shap_values.abs().mean(axis=0)

    # Create a DataFrame for sorting and plotting
    shap_summary = mean_abs_shap.sort_values(ascending=False).reset_index()
    shap_summary.columns = ["Feature", "Mean |SHAP Value|"]

    # Create the bar plot using Plotly
    fig = px.bar(
        shap_summary,
        x="Mean |SHAP Value|",
        y="Feature",
        orientation='h',
        title=f"SHAP Feature Importance (Class {target_class})",
        labels={"Mean |SHAP Value|": "Mean |SHAP Value|"},
        color="Mean |SHAP Value|",
        color_continuous_scale="Blues"
    )

    fig.update_layout(
        height=600,
        xaxis_title="Mean Absolute SHAP Value",
        yaxis_title="Feature",
        yaxis=dict(autorange="reversed")  # Reverse to rank features top-down
    )

    return fig

@callback(
    Output('geospatial-shap-map', 'figure'),
    Input('feature-dropdown', 'value')
)
def update_geospatial_map(selected_feature):
    # Ensure both columns are converted to string before concatenation
    crash_data.df['hover_text'] = crash_data.df['Unfallklasse Bestimmt'].astype(str) + '<br>Unsicherheits-Score: ' + crash_data.df['Unsicherheits-Score'].astype(str)

    # Create scatter map
    fig = go.Figure(go.Scattermapbox(
        lat=crash_data.df['Latitude'],
        lon=crash_data.df['Longitude'],
        mode='markers',
        marker=dict(
            size=12,
            color=crash_data.df[selected_feature],  # Color by selected SHAP feature
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="SHAP Value")
        ),
        text=crash_data.df['hover_text'],  # Hover info with both classes and Unsicherheits-Score
    ))

    # Update map layout
    fig.update_layout(
        mapbox_style="carto-positron",  # Choose a map style
        mapbox_center={"lat": crash_data.df['Latitude'].mean(), "lon": crash_data.df['Longitude'].mean()},
        mapbox_zoom=9,
        mapbox=dict(
            zoom=9,
            center=dict(lat=crash_data.df['Latitude'].mean(), lon=crash_data.df['Longitude'].mean()),
            accesstoken="your_mapbox_access_token"
        ),
        title=f"SHAP Values für ausgewählte Features",
        dragmode="zoom"  # Enable zoom interaction
    )
    return fig
