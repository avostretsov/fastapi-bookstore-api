"""
Application entry point.
"""
import logging
import uvicorn

from app.db.init_db import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> None:
    """
    Main function to initialize database and start application.
    """
    logger.info("Initializing service")
    
    # Initialize database
    init_db()
    
    logger.info("Service initialized")


if __name__ == "__main__":
    # Run initialization
    main()
    
    # Run application
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)