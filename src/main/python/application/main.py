from src.main.python.application.dashboard.dashboard import app
import logging

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    logger = logging.getLogger('dashboard')
    logger.info("Starte die Dash-App...")
    app.run(debug=True)