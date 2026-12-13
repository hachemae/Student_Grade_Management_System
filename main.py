"""
Student Grade Management System - Main Entry Point
"""

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from src.common.logger import logger
from src.common.constants import APP_NAME, APP_VERSION
from src.infrastructure.database.connection import initialize_database
from src.presentation.main_window import MainWindow
from src.presentation.styles import apply_stylesheet


def main():
    """Main application entry point"""
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")

    try:
        # Initialize database
        logger.info("Initializing database...")
        db_manager = initialize_database()
        logger.info("Database initialized successfully")

        # Create Qt application
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion(APP_VERSION)
        app.setOrganizationName("SGMS")
        
        # Apply stylesheet
        apply_stylesheet(app)

        # Create and show main window
        main_window = MainWindow()
        main_window.show()

        logger.info("Application started successfully")

        # Run application event loop
        exit_code = app.exec()

        logger.info(f"Application exiting with code {exit_code}")
        sys.exit(exit_code)

    except Exception as e:
        logger.exception(f"Fatal error during application startup: {e}")
        
        # Show error dialog if Qt is available
        try:
            app = QApplication.instance()
            if app is None:
                app = QApplication(sys.argv)
            
            QMessageBox.critical(
                None,
                "Startup Error",
                f"Failed to start application:\n\n{str(e)}\n\nCheck logs for details.",
            )
        except:
            pass
        
        sys.exit(1)


if __name__ == "__main__":
    main()
