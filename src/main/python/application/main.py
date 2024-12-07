from dashboard import app
import logging

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    logger = logging.getLogger('dashboard')
    logger.info("\nStarte die Dash-App...")
    app.run_server(debug=True)