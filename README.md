# Dashboard Visualization: Accidents in Mayence

This repository contains a data visualization project designed to explore, analyze, and interact with accident-related data. The dashboard is built using Python, Dash, Plotly, and Dash Bootstrap Components.

## Features

- **Interactive Map**: Visualize accident locations with Mapbox. Select specific crashes to see detailed SHAP waterfall plots.
- **Filters**:
  - By accident type (e.g., Unfalltyp, Unfallart).
  - Street and light conditions.
  - Date ranges with a fully interactive monthly slider.
  - Uncertainty Score (filtering accidents with adjustable confidence levels).
- **SHAP Value Analysis**:
  - SHAP waterfall plots dynamically update based on user interaction with the map.
  - Confusion matrix visualizations with selectable squares to filter crash classes.
  - Clickable features in SHAP plots to dynamically include or exclude specific attributes.
- **Data-driven Insights**:
  - Interactive filtering based on accident categories, SHAP impact visualization, and ML predictions.
  - Summary statistics and detailed breakdowns of predictions and ground truth outcomes.

## Setup

### Prerequisites
- Python 3.8+
- pip or a similar package manager

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/accident-dashboard.git
   cd accident-dashboard
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Ensure that the required dataset is available in `data/` or the path defined in the `data_loader` module if you choose to use a different file.

5. Run the application from repository root:
   ```bash
   python -m ./src/main/python/application/main.py
   ```

6. Open your browser and visit:
   ```
   http://127.0.0.1:8050
   ```

## Project Structure

```
accident-dashboard/
|-- app.py                       # Entry point of the application
|-- assets/                      # Contains CSS and static files for Dash styling
|-- src/
    |-- main/
        |-- python/
            |-- application/
                |-- pages/       # Individual Dash pages, including the main dashboard
                |-- data/        # Modules for loading and preprocessing data
                |-- plots/       # Helper functions for building plots
|-- requirements.txt             # Python dependencies
|-- README.md                    # Project overview and setup guide
```

## Key Technologies

- **Dash**: A web framework for building interactive web applications in Python.
- **Plotly**: A library for creating high-quality plots and visualizations.
- **Dash Bootstrap Components**: Simplifies styling with prebuilt Bootstrap components.
- **Pandas**: For data manipulation and processing.
- **Numpy**: Numerical operations for SHAP value calculations.

## Contribution

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a branch for your feature or bug fix (`git checkout -b feature-name`).
3. Make your changes and test thoroughly.
4. Submit a pull request explaining your modifications.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

If you have any questions or suggestions, please feel free to open an issue or contact me directly.

