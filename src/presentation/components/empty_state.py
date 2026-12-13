"""Reusable empty-state presentation component."""

from typing import Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton

from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class EmptyState(QWidget):
    """Centered empty state with Lucide icon, message, and optional action."""

    def __init__(
        self,
        icon_name: str,
        title: str,
        description: str,
        action_text: Optional[str] = None,
        action_icon: Optional[str] = None,
        parent=None,
    ):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(32, 48, 32, 48)
        layout.setSpacing(10)

        icon_label = QLabel()
        icon_label.setFixedSize(52, 52)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(
            f"background-color: {Colors.SURFACE_HOVER}; border-radius: 26px;"
        )
        icon_label.setPixmap(get_icon(icon_name, Colors.TEXT_SECONDARY, 24).pixmap(24, 24))
        layout.addWidget(icon_label, 0, Qt.AlignCenter)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("SectionTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)

        self.desc_label = QLabel(description)
        self.desc_label.setObjectName("MutedText")
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setWordWrap(True)
        self.desc_label.setMaximumWidth(380)
        layout.addWidget(self.desc_label)

        self.action_button: Optional[QPushButton] = None
        if action_text:
            layout.addSpacing(6)
            self.action_button = QPushButton(action_text)
            self.action_button.setProperty("variant", "primary")
            self.action_button.setCursor(Qt.PointingHandCursor)
            if action_icon:
                self.action_button.setIcon(get_icon(action_icon, Colors.SURFACE, 16))
                self.action_button.setIconSize(QSize(16, 16))
            layout.addWidget(self.action_button, 0, Qt.AlignCenter)

    def set_message(self, title: str, description: str):
        """Update empty state title and description dynamically."""
        self.title_label.setText(title)
        self.desc_label.setText(description)
