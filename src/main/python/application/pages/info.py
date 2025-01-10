import dash
from dash import html, dcc

dash.register_page(__name__, path='/')
with open('info-page.md', 'r', encoding='utf-8') as file:
    markdown_content = file.read()
layout = html.Div([
    dcc.Markdown(markdown_content)
], style={"padding": "10px", "border": "1px solid black", "borderRadius": "5px"})
