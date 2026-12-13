"""Centralized design tokens and Qt Style Sheets (QSS) for SGMS."""


class Colors:
    """University administration color palette."""

    # Brand & Accents
    PRIMARY_NAVY = "#173B66"
    PRIMARY_NAVY_HOVER = "#122E50"
    PRIMARY_NAVY_PRESSED = "#0D233D"
    SIDEBAR_ACTIVE_BG = "#1E4A7D"
    SIDEBAR_HOVER_BG = "#1B4370"
    SIDEBAR_BORDER = "#244D7E"

    SECONDARY_BLUE = "#2563EB"
    SECONDARY_BLUE_HOVER = "#1D4ED8"
    SECONDARY_BLUE_PRESSED = "#1E40AF"
    SECONDARY_BLUE_SOFT = "#EFF6FF"

    # Neutrals
    BACKGROUND = "#F5F7FA"
    SURFACE = "#FFFFFF"
    SURFACE_SUBTLE = "#F8FAFC"
    SURFACE_HOVER = "#F1F5F9"

    TEXT_PRIMARY = "#1E293B"
    TEXT_SECONDARY = "#64748B"
    TEXT_MUTED = "#94A3B8"
    TEXT_ON_NAVY = "#F8FAFC"
    TEXT_ON_NAVY_MUTED = "#CBD5E1"

    BORDER = "#E2E8F0"
    BORDER_STRONG = "#CBD5E1"

    # Semantic
    SUCCESS = "#15803D"
    SUCCESS_SOFT = "#DCFCE7"
    WARNING = "#D97706"
    WARNING_SOFT = "#FEF3C7"
    DANGER = "#DC2626"
    DANGER_HOVER = "#B91C1C"
    DANGER_PRESSED = "#991B1B"
    DANGER_SOFT = "#FEE2E2"

    DISABLED_BG = "#F1F5F9"
    DISABLED_TEXT = "#94A3B8"
    DISABLED_BORDER = "#E2E8F0"


class Typography:
    """Font family and size tokens."""

    FONT_FAMILY = "Segoe UI"
    SIZE_TITLE = 20
    SIZE_SECTION = 15
    SIZE_BODY = 13
    SIZE_CAPTION = 12
    SIZE_SMALL = 11


class Spacing:
    """Consistent spacing scale (px)."""

    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32


class Radius:
    """Consistent border radius tokens (px)."""

    SM = 4
    MD = 6
    LG = 8


def build_stylesheet() -> str:
    """Generate the unified application QSS from design tokens."""
    c = Colors
    t = Typography
    r = Radius

    return f"""
/* Base & Window */
QWidget {{
    font-family: "{t.FONT_FAMILY}", "Segoe UI", Arial, sans-serif;
    font-size: {t.SIZE_BODY}px;
    color: {c.TEXT_PRIMARY};
}}

QMainWindow, QDialog {{
    background-color: {c.BACKGROUND};
    color: {c.TEXT_PRIMARY};
}}

QMessageBox {{
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
}}

QMessageBox QLabel {{
    color: {c.TEXT_PRIMARY};
}}

/* Menu Bar */
QMenuBar {{
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
    border-bottom: 1px solid {c.BORDER};
    padding: 2px 8px;
}}

QMenuBar::item {{
    padding: 6px 12px;
    background-color: transparent;
    border-radius: {r.SM}px;
}}

QMenuBar::item:selected {{
    background-color: {c.SURFACE_HOVER};
    color: {c.PRIMARY_NAVY};
}}

QMenuBar::item:pressed {{
    background-color: {c.SECONDARY_BLUE_SOFT};
}}

/* Menus */
QMenu {{
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
    border: 1px solid {c.BORDER};
    padding: 4px;
}}

QMenu::item {{
    padding: 6px 24px 6px 12px;
    border-radius: {r.SM}px;
}}

QMenu::item:selected {{
    background-color: {c.SECONDARY_BLUE_SOFT};
    color: {c.PRIMARY_NAVY};
}}

/* Sidebar Shell (Floating Rounded Card) */
QWidget#SidebarWrapper {{
    background-color: {c.BACKGROUND};
}}

QFrame#Sidebar {{
    background-color: {c.PRIMARY_NAVY};
    border: 1px solid {c.PRIMARY_NAVY_PRESSED};
    border-radius: 16px;
}}

QWidget#SidebarHeader {{
    background-color: transparent;
    border-bottom: 1px solid {c.SIDEBAR_BORDER};
}}

QLabel#SidebarAppName {{
    color: {c.SURFACE};
    font-size: 14px;
    font-weight: 700;
}}

QLabel#SidebarAppSubtitle {{
    color: {c.TEXT_ON_NAVY_MUTED};
    font-size: {t.SIZE_SMALL}px;
}}

QLabel#SidebarSectionLabel {{
    color: {c.TEXT_ON_NAVY_MUTED};
    font-size: {t.SIZE_SMALL}px;
    font-weight: 600;
    letter-spacing: 0.5px;
}}

QLineEdit#SidebarSearch {{
    background-color: {c.SIDEBAR_HOVER_BG};
    color: {c.SURFACE};
    border: 1px solid {c.SIDEBAR_BORDER};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: {t.SIZE_CAPTION}px;
}}

QLineEdit#SidebarSearch:focus {{
    border: 1px solid #93C5FD;
    background-color: {c.SIDEBAR_ACTIVE_BG};
}}

QPushButton#SidebarToggleButton {{
    background-color: {c.SURFACE};
    color: {c.PRIMARY_NAVY};
    border: 1px solid {c.BORDER};
    border-radius: 14px;
    padding: 0px;
    min-height: 28px;
}}

QPushButton#SidebarToggleButton:hover {{
    background-color: {c.SECONDARY_BLUE_SOFT};
    border-color: #93C5FD;
}}

QFrame#SidebarActivePill {{
    background-color: {c.SURFACE};
    border-radius: 10px;
}}

QFrame#SidebarHoverPill {{
    background-color: {c.SIDEBAR_HOVER_BG};
    border: 1px solid #3B6AA0;
    border-radius: 10px;
}}

QPushButton#SidebarNavButton {{
    background-color: transparent;
    color: {c.TEXT_ON_NAVY_MUTED};
    border: none;
    border-radius: 10px;
    padding: 10px 12px;
    text-align: left;
    font-size: {t.SIZE_BODY}px;
    font-weight: 500;
    min-height: 22px;
}}

QPushButton#SidebarNavButton:hover {{
    background-color: transparent;
    color: {c.SURFACE};
}}

QPushButton#SidebarNavButton:focus {{
    border: 1px solid #93C5FD;
}}

QPushButton#SidebarNavButton[active="true"] {{
    background-color: transparent;
    color: {c.PRIMARY_NAVY};
    font-weight: 700;
}}

QPushButton#SidebarNavButton[active="true"]:hover {{
    background-color: transparent;
    color: {c.PRIMARY_NAVY};
}}

QPushButton#SidebarLevelCard {{
    background-color: {c.SIDEBAR_HOVER_BG};
    color: {c.SURFACE};
    border: 1px solid {c.SIDEBAR_BORDER};
    border-radius: 10px;
    padding: 8px 10px;
    text-align: left;
    font-size: {t.SIZE_CAPTION}px;
    font-weight: 600;
}}

QPushButton#SidebarLevelCard:hover {{
    background-color: {c.SIDEBAR_ACTIVE_BG};
    border-color: #93C5FD;
}}

QLabel#SidebarFooter {{
    color: {c.TEXT_ON_NAVY_MUTED};
    font-size: {t.SIZE_SMALL}px;
}}

/* Surfaces & Cards */
QFrame#SurfaceCard, QFrame#StatCard {{
    background-color: {c.SURFACE};
    border: 1px solid {c.BORDER};
    border-radius: {r.LG}px;
}}

QFrame#PageHeader {{
    background-color: {c.SURFACE};
    border-bottom: 1px solid {c.BORDER};
}}

QLabel#PageTitle {{
    color: {c.TEXT_PRIMARY};
    font-size: {t.SIZE_TITLE}px;
    font-weight: 700;
}}

QLabel#PageSubtitle {{
    color: {c.TEXT_SECONDARY};
    font-size: {t.SIZE_BODY}px;
}}

QLabel#SectionTitle {{
    color: {c.TEXT_PRIMARY};
    font-size: {t.SIZE_SECTION}px;
    font-weight: 600;
}}

QLabel#StatValue {{
    color: {c.TEXT_PRIMARY};
    font-size: 24px;
    font-weight: 700;
}}

QLabel#StatLabel {{
    color: {c.TEXT_SECONDARY};
    font-size: {t.SIZE_CAPTION}px;
    font-weight: 500;
}}

QLabel#MutedText {{
    color: {c.TEXT_SECONDARY};
    font-size: {t.SIZE_CAPTION}px;
}}

/* Validation Banner */
QFrame#ErrorBanner {{
    background-color: {c.DANGER_SOFT};
    border: 1px solid #FCA5A5;
    border-radius: {r.MD}px;
}}

QLabel#ErrorBannerText {{
    color: {c.DANGER};
    font-size: {t.SIZE_CAPTION}px;
    font-weight: 500;
}}

/* Buttons */
QPushButton {{
    background-color: {c.PRIMARY_NAVY};
    color: {c.SURFACE};
    border: 1px solid {c.PRIMARY_NAVY};
    border-radius: {r.MD}px;
    padding: 7px 16px;
    font-size: {t.SIZE_BODY}px;
    font-weight: 600;
    min-height: 20px;
}}

QPushButton:hover {{
    background-color: {c.PRIMARY_NAVY_HOVER};
    border-color: {c.PRIMARY_NAVY_HOVER};
}}

QPushButton:pressed {{
    background-color: {c.PRIMARY_NAVY_PRESSED};
    border-color: {c.PRIMARY_NAVY_PRESSED};
}}

QPushButton:focus {{
    border: 2px solid {c.SECONDARY_BLUE};
}}

QPushButton:disabled {{
    background-color: {c.DISABLED_BG};
    color: {c.DISABLED_TEXT};
    border: 1px solid {c.DISABLED_BORDER};
}}

/* Primary Accent Button */
QPushButton[variant="primary"] {{
    background-color: {c.PRIMARY_NAVY};
    color: {c.SURFACE};
    border: 1px solid {c.PRIMARY_NAVY};
}}

QPushButton[variant="primary"]:hover {{
    background-color: {c.PRIMARY_NAVY_HOVER};
    border-color: {c.PRIMARY_NAVY_HOVER};
}}

QPushButton[variant="primary"]:pressed {{
    background-color: {c.PRIMARY_NAVY_PRESSED};
}}

QPushButton[variant="primary"]:disabled {{
    background-color: {c.DISABLED_BG};
    color: {c.DISABLED_TEXT};
    border: 1px solid {c.DISABLED_BORDER};
}}

/* Secondary Button */
QPushButton[variant="secondary"] {{
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
    border: 1px solid {c.BORDER_STRONG};
}}

QPushButton[variant="secondary"]:hover {{
    background-color: {c.SURFACE_HOVER};
    border-color: {c.TEXT_MUTED};
}}

QPushButton[variant="secondary"]:pressed {{
    background-color: {c.BORDER};
}}

QPushButton[variant="secondary"]:focus {{
    border: 2px solid {c.SECONDARY_BLUE};
}}

QPushButton[variant="secondary"]:disabled {{
    background-color: {c.DISABLED_BG};
    color: {c.DISABLED_TEXT};
    border: 1px solid {c.DISABLED_BORDER};
}}

/* Danger Button */
QPushButton[variant="danger"] {{
    background-color: {c.SURFACE};
    color: {c.DANGER};
    border: 1px solid #FCA5A5;
}}

QPushButton[variant="danger"]:hover {{
    background-color: {c.DANGER};
    color: {c.SURFACE};
    border-color: {c.DANGER};
}}

QPushButton[variant="danger"]:pressed {{
    background-color: {c.DANGER_PRESSED};
    color: {c.SURFACE};
    border-color: {c.DANGER_PRESSED};
}}

QPushButton[variant="danger"]:disabled {{
    background-color: {c.DISABLED_BG};
    color: {c.DISABLED_TEXT};
    border: 1px solid {c.DISABLED_BORDER};
}}

/* Tables */
QTableWidget {{
    background-color: {c.SURFACE};
    alternate-background-color: {c.SURFACE_SUBTLE};
    color: {c.TEXT_PRIMARY};
    selection-background-color: {c.SECONDARY_BLUE_SOFT};
    selection-color: {c.TEXT_PRIMARY};
    border: 1px solid {c.BORDER};
    border-radius: {r.MD}px;
    gridline-color: {c.BORDER};
}}

QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid {c.BORDER};
}}

QTableWidget::item:selected {{
    background-color: {c.SECONDARY_BLUE_SOFT};
    color: {c.TEXT_PRIMARY};
}}

QHeaderView::section {{
    background-color: {c.SURFACE_SUBTLE};
    color: {c.TEXT_SECONDARY};
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid {c.BORDER};
    border-right: 1px solid {c.BORDER};
    font-size: {t.SIZE_CAPTION}px;
    font-weight: 600;
    text-align: left;
}}

QHeaderView::section:last {{
    border-right: none;
}}

/* Inputs */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit {{
    padding: 7px 10px;
    border: 1px solid {c.BORDER_STRONG};
    border-radius: {r.MD}px;
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
    min-height: 20px;
}}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus,
QTextEdit:focus, QPlainTextEdit:focus {{
    border: 2px solid {c.SECONDARY_BLUE};
}}

QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{
    background-color: {c.DISABLED_BG};
    color: {c.DISABLED_TEXT};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background-color: {c.SURFACE};
    color: {c.TEXT_PRIMARY};
    border: 1px solid {c.BORDER};
    selection-background-color: {c.SECONDARY_BLUE_SOFT};
    selection-color: {c.TEXT_PRIMARY};
}}

/* Group Box */
QGroupBox {{
    background-color: {c.SURFACE};
    border: 1px solid {c.BORDER};
    border-radius: {r.LG}px;
    margin-top: 12px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
    color: {c.TEXT_PRIMARY};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 6px;
    background-color: {c.SURFACE};
    color: {c.PRIMARY_NAVY};
}}

/* Status Bar */
QStatusBar {{
    background-color: {c.SURFACE};
    color: {c.TEXT_SECONDARY};
    border-top: 1px solid {c.BORDER};
    font-size: {t.SIZE_CAPTION}px;
}}

/* Scroll Bars */
QScrollBar:vertical {{
    border: none;
    background-color: {c.BACKGROUND};
    width: 10px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background-color: {c.BORDER_STRONG};
    min-height: 24px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {c.TEXT_MUTED};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    border: none;
    background-color: {c.BACKGROUND};
    height: 10px;
    margin: 0;
}}

QScrollBar::handle:horizontal {{
    background-color: {c.BORDER_STRONG};
    min-width: 24px;
    border-radius: 5px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {c.TEXT_MUTED};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}
"""
