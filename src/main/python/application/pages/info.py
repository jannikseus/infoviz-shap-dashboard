import dash
from dash import html, dcc

dash.register_page(__name__, path='/')

layout = html.Div([
    dcc.Markdown('''
## Anforderungen
### Technologische Rahmenbedingungen
- [x] Webanwendung
- [x] Einsatz von Visualisierungs-API, die mit den Dozenten abgestimmt ist
- [x] (nur beim Entwickeln nicht in der Anwendung selbst) Einsatz von ML/KI basierten Tools für Visualisierungen zulässig, ggf. sogar gewünscht, sofern dies klar bei den Ergebnissen dargestellt ist
- [x] Verständnis/Bezüge zwischen den genutzten Visualisierungen und den theoretischen Einordnungen aus der Vorlesung
    
### Grundlegende Visualisierung
- [x] Darstellung aller Verkehrsunfälle
- [x] Filteroption nach Datum und Uhrzeit
- [x] Ggf. Metadaten als zusätzliche Informationen

### ML
- [x] Integration der vorhergesagten Klasse in die Visualisierung
- [x] Integration der Wahrscheinlichkeiten und Unsicherheitsfaktor

### XAI
- [x] Integration der SHAP values in die Visualisierung
- [x] Versch. Visualisierungsformen testen und diskutieren z.B. Wie viele Features kann man sinnvoll auf einmal darstellen?
- [x] Lösen der Darstellung als punktuelle oder flächenmäßige Visualisierung
- [ ] Lösen der Darstellung als flächenmäßige Visualisierung
- [x] Integration der Modellunsicherheit in die Visualisierung

### Sonstiges
 - [ ] Sortieren der Werte bei farblichen Markierungen für besseres Vergleichen der Datenpunkte
 - [ ] Zusammenführen einzelner Visualisierungen in eine Gesamtvisualisierung
 - [ ] Verwendung alternativer Visualisierungen, die besser geeignet sind (Feedback?)
## Hintergrund dieses Projektes

Es wurde eine Machine Learning Modell (XGBoost) entwickelt, welches Verkehrsunfälle nach ihrem Ausgang klassifiziert. Faktoren wie Licht, Straßenbeschaffenheit oder
Unfallbeteiligte wurde dafür genutzt. Als Zielklasse gibt es Unfälle mit Leichtverletzten,
Schwerverletzten oder Unfälle mit tödlichem Ausgang. Die erste Aufgabe ist die Visualisierung der wahren und der bestimmten Klasse. Da nicht nur die bestimmte Klasse
bekannt ist, sondern auch die Wahrscheinlichkeiten aller Klassen, kann auch ein Unsicherheitsfaktor berechnet werden. Dieser muss in die Visualisierung integriert wer-
den, um Vertrauen in das Modell durch verbesserte Transparenz zu gewährleisten. Es
muss klar ersichtlich sein, wo und wann das Modell richtig oder falsch liegt, aber auch
wo und wann es sich eher sicher (1 Klasse hat eine hohe Wahrscheinlichkeiten) oder
unsicher ist (gleichmäßige Verteilung der Wahrscheinlichkeiten).

Um das Modell transparenter zu machen und Einflüsse auf Verkehrsunfälle zu analysieren und interpretieren, wurde anschließend XAI (explainable artifical intelligence)
genutzt. Als Technik wurde SHAP verwendet (https://shap.readthedocs.io/en/stable/). SHAP liefert für jede Wahrscheinlichkeit in einer Klassifizierung
eine lokale Erklärung in Form von Einflüssen jedes einzelnes Features. Im Falle von 3
Klassen, gibt es für eine Klassifizierung im Modell also 3 SHAP-Werte für jedes Feature.
SHAP liefert zwar auch eigene simple Plots, jedoch keine mit räumlichem Bezug. Aufgabe ist hier anschließend SHAP in die bestehende Visualisierung zu integrieren. Hier
kann überlegt werden, ob eine punktuelle Visualisierung realisiert wird (jeder Unfall
einzeln), oder ob die Unfälle mit ihren Daten flächenmäßig zusammengefasst werden,
z.B. nach Cluster oder Stadtteilen. Wichtig ist, dass weiterhin die XAI-Komponente mit
der Modellunsicherheit zusammen visualisiert wird

## Datenbereitstellung
- **Unfalldaten.csv**
  - a. Unfallorte in Mainz mit wahrem Ausgang
  - b. Feature-Werte für das Training des ML Modells.
  - c. Klassifizierter Ausgang und Wahrscheinlichkeiten aller 3 Klassen
  - d. Unsicherheitsfaktor
  - e. SHAP values der Features für jede Wahrscheinlichkeiten
    - SHAP value = Einfluss eines Features auf eine Wahrscheinlichkeit
    - Summe SHAPs = Differenz base value zu Klassifizierung
    - Base value = Mittlere Prediction des ML Modells

- **Info.txt**
  - a. Informationen zu allen Spalten in der csv.


    ''')
], style={"padding": "10px", "border": "1px solid black", "borderRadius": "5px"})
