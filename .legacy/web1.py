# -*- coding: utf-8 -*-
"""
Created on Thu Dec  5 11:22:31 2024

@author: User
"""

from dash import Dash, dcc, html, Input, Output
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
from sklearn.metrics import confusion_matrix

# Datei laden und vorbereiten
file_path = r"C:\Users\User\Downloads\Verkehrsunfalldaten.csv"
data = pd.read_csv(file_path, delimiter=';')

def convert_german_decimal(df):
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                df[col] = df[col].str.replace(',', '.').astype(float)
            except:
                pass
    return df

data = convert_german_decimal(data)

# Dash-App initialisieren
app = Dash(__name__)

# App-Layout
app.layout = html.Div([
    html.H1("Verkehrsunfalldaten Dashboard"),
    
    dcc.Tabs([
        dcc.Tab(label="Konfusionsmatrix", children=[
            dcc.Graph(id='confusion-matrix'),
        ]),
        dcc.Tab(label="Klassifikationswahrscheinlichkeiten", children=[
            dcc.Graph(id='classification-probabilities'),
        ]),
        dcc.Tab(label="Zeitliche Entwicklung", children=[
            dcc.Graph(id='time-series'),
        ]),
        dcc.Tab(label="SHAP-Werte", children=[
            dcc.Graph(id='shap-values'),
        ]),
    ]),
])

# Callbacks für Diagramme

@app.callback(
    Output('confusion-matrix', 'figure'),
    Input('confusion-matrix', 'id')  # Trigger ist der Tabwechsel
)
def update_confusion_matrix(_):
    required_cols = ['Unfallklasse Wahr', 'Unfallklasse Vorhersage']
    if not all(col in data.columns for col in required_cols):
        return go.Figure()

    cm = confusion_matrix(data['Unfallklasse Wahr'], data['Unfallklasse Vorhersage'])
    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=['Leicht', 'Schwer', 'Tödlich'],
            y=['Leicht', 'Schwer', 'Tödlich'],
            colorscale='Blues',
            showscale=True,
        )
    )
    fig.update_layout(title="Konfusionsmatrix der Unfallklassifikation", xaxis_title="Vorhergesagte Klasse", yaxis_title="Tatsächliche Klasse")
    return fig

@app.callback(
    Output('classification-probabilities', 'figure'),
    Input('classification-probabilities', 'id')
)
def update_classification_probabilities(_):
    prob_columns = [col for col in data.columns if col.startswith('Wahrscheinlichkeit_')]
    if not prob_columns:
        return go.Figure()

    fig = px.box(data[prob_columns], points="all", labels={'value': 'Wahrscheinlichkeit', 'variable': 'Klasse'})
    fig.update_layout(title="Verteilung der Klassifikationswahrscheinlichkeiten")
    return fig

@app.callback(
    Output('time-series', 'figure'),
    Input('time-series', 'id')
)
def update_time_series(_):
    if 'Jahr' not in data.columns or 'Unfallart' not in data.columns:
        return go.Figure()

    accident_types_per_year = data.groupby(['Jahr', 'Unfallart']).size().unstack(fill_value=0)
    fig = px.area(accident_types_per_year, title="Zeitliche Entwicklung der Unfallarten")
    fig.update_layout(xaxis_title="Jahr", yaxis_title="Anzahl der Unfälle")
    return fig

@app.callback(
    Output('shap-values', 'figure'),
    Input('shap-values', 'id')
)
def update_shap_values(_):
    shap_columns = [col for col in data.columns if col.startswith('SHAP_')]
    if not shap_columns:
        return go.Figure()

    fig = px.box(data[shap_columns], labels={'value': 'SHAP-Wert', 'variable': 'Feature'}, title="Verteilung der SHAP-Werte")
    return fig

# Server starten
if __name__ == '__main__':
    app.run_server(debug=True)
