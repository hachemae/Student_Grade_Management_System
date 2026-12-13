"""Centralized SVG icon loader for Lucide icons and application logo."""

from pathlib import Path
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer

ASSETS_DIR = Path(__file__).parent / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
LOGO_PATH = ASSETS_DIR / "logo.svg"


def get_logo_icon() -> QIcon:
    """Return the application logo as a QIcon."""
    if LOGO_PATH.exists():
        return QIcon(str(LOGO_PATH))
    return QIcon()


def get_logo_pixmap(size: int = 36) -> QPixmap:
    """Render the application logo SVG to a crisp QPixmap."""
    if not LOGO_PATH.exists():
        return QPixmap()
    renderer = QSvgRenderer(str(LOGO_PATH))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return pixmap


def get_icon(name: str, color: str = "#1E293B", size: int = 18) -> QIcon:
    """Load a Lucide SVG icon by name, recolored to the requested hex color."""
    svg_path = ICONS_DIR / f"{name}.svg"
    if not svg_path.exists():
        return QIcon()

    svg_content = svg_path.read_text(encoding="utf-8")
    tinted = svg_content.replace('stroke="currentColor"', f'stroke="{color}"')

    renderer = QSvgRenderer(tinted.encode("utf-8"))
    pixmap = QPixmap(QSize(size, size))
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)
