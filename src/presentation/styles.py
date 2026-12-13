"""Qt Style Sheets (QSS) application entry point."""

from PySide6.QtGui import QColor, QFont, QPalette

from src.presentation.theme import Colors, Typography, build_stylesheet

MAIN_STYLESHEET = build_stylesheet()


def apply_stylesheet(app):
    """
    Apply unified design system palette, font, and stylesheet to QApplication.

    Args:
        app: QApplication instance
    """
    app.setStyle("Fusion")
    app.setFont(QFont(Typography.FONT_FAMILY, 10))

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(Colors.BACKGROUND))
    palette.setColor(QPalette.WindowText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.Base, QColor(Colors.SURFACE))
    palette.setColor(QPalette.AlternateBase, QColor(Colors.SURFACE_SUBTLE))
    palette.setColor(QPalette.Text, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.Button, QColor(Colors.SURFACE))
    palette.setColor(QPalette.ButtonText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.Highlight, QColor(Colors.SECONDARY_BLUE_SOFT))
    palette.setColor(QPalette.HighlightedText, QColor(Colors.TEXT_PRIMARY))
    app.setPalette(palette)

    app.setStyleSheet(MAIN_STYLESHEET)
