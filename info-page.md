# Marks and Channels in the Crash Data Dashboard

This page outlines the visualizations implemented in the crash data dashboard, explaining the marks, channels, and their reasoning, inspired by Tamara Munzner's theory of **Marks and Channels**. The structure identifies key components, associated visualization strategies, and their alignment with data representation goals.
It also provides an overview of the visualization logic and serves as a reference for interpreting the dashboard's interactive elements.


---

## 1. **Map Visualization**
### Description:
A scatter map with geographical crash locations using **Latitudes** and **Longitudes**.

### Marks:
- **Points**: Represent individual crash locations.

### Channels:
- **Position (x, y)**: Used to spatially encode latitude and longitude.
- **Color**: Encodes the most impactful SHAP feature affecting the crash's prediction class.
- **Size**: Encodes SHAP value magnitude, highlighting the relative contribution of each feature.

### Reasoning:
The map utilizes **position** for location and **color** for categorical feature encoding (most impactful SHAP feature). **Size** highlights key crashes with strong SHAP influences, allowing quick identification of areas requiring attention.

---

## 2. **Confusion Matrix**
### Description:
A grid plot showing a confusion matrix for predicted (`Bestimmt`) and actual (`Wahr`) crash classes.

### Marks:
- **Rectangles**: Represent grid cells, one per combination of predicted vs actual class.

### Channels:
- **Color**: Encodes cell magnitude (e.g., number of crashes) via a sequential color scale.
- **Position (x, y)**: Encodes categories for "actual" (row) and "predicted" (column).

### Reasoning:
The matrix uses **color** to encode cell magnitude. Rectangles simplify data interaction (click for filtering). Labels ensure categorical clarity.

---

## 3. **Range Sliders**
### Description:
Interactive range sliders for temporal (month, hour) and metric filtering (e.g., SHAP percentage, uncertainty).

### Marks:
- **Lines/Tracks**: Represent ranges visually.
- **Text**: Numeric labels anchor slider positions.

### Channels:
- **Position (1D)**: Encodes the temporal or metric range along the slider track.

### Reasoning:
Sliders simplify filtering large datasets through intuitive numeric ranges. For instance, the "hourly" slider adjusts the dataset by accident occurrence time.

---

## 4. **Districts Dropdown and Lasso Filter**
### Description:
A Filter that allows (un-)selecting the specific districts or selected areas of the dataset.
### Marks:
- **Dropdown**: Represents the list of districts.

### Channels:
- **Selection State (Presence/Absence)**: Applied as a binary toggle.
- **Labels/Text**: Ensure clarity of filter purpose.

### Reasoning:
The dropdown simplifies the selection of specific districts, focusing on relevant areas for analysis. It enables users to explore district-specific patterns and trends.
Moreover, for further manual selection, it is also possible to to this areal filtering by using the lasso tool on the map.
---

## 5. **SHAP Waterfall Plot**
### Description:
A visual breakdown of SHAP values, showing feature contributions to a prediction.

### Marks:
- **Arrows**: Represent feature value contributions to the final prediction.

### Channels:
- **Color, Direction**: Encodes contribution direction (green: positive, red: negative).
- **Length/Size**: Represents the SHAP value magnitude.
- **Position (x-axis)**: Shows features.
- **Position (y-axis)**: Aggregated impact ending with the prediction score.

### Reasoning:
The plot decomposes the decision into visual steps for explainability, emphasizing relative contributions via size and positive/negative direction via color.

---

## 6. **Time-Based Animation**
### Description:
Interactive temporal animation controls the progression of events (e.g., crashes over time).

### Marks:
- **Points** (same as the map).

### Channels:
- **Temporal Position**: Time advances, changing visibility and attributes dynamically.

### Reasoning:
Animations add a temporal lens to static data, illustrating the evolution of events like monthly or yearly crash patterns.

---

## 7. **Filter Controls (Checklist, Toggles)**
### Description:
Filtering interacts with map and confusion matrix visualizations.

### Marks:
- **Boxes (Toggles/Checkboxes)**: Encodes enabled/disabled filters.

### Channels:
- **Selection State (Presence/Absence)**: Applied as a binary toggle.
- **Labels/Text**: Ensure clarity of filter purpose.

### Reasoning:
Interactivity focuses user attention on relevant subgroups of data, dynamically altering visual outputs and aiding exploration.

---

## References

- Munzner, Tamara. [Marks and Channels](https://www.csl.mtu.edu/cs5631.ck/common/05-Marks-Channels.pdf): Theory on effective visualization encodings.
- Dash and Plotly Documentation for implementing interactive dashboards.

---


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
 - [x] Sortieren der Werte bei farblichen Markierungen für besseres Vergleichen der Datenpunkte
 - [x] Zusammenführen einzelner Visualisierungen in eine Gesamtvisualisierung
 - [x] Verwendung alternativer Visualisierungen, die besser geeignet sind (umgesetzt nach Feedback)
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
