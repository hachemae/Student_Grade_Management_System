"""Statistic summary card component for the dashboard and reports."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel

from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class StatCard(QFrame):
    """Clean administrative metric card displaying real database counts."""

    def __init__(
        self,
        label: str,
        value: str = "0",
        icon_name: str = "users",
        accent_color: str = Colors.PRIMARY_NAVY,
        soft_bg: str = Colors.SECONDARY_BLUE_SOFT,
        subtitle: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("StatCard")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(14)

        icon_box = QLabel()
        icon_box.setFixedSize(42, 42)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet(
            f"background-color: {soft_bg}; border-radius: 8px;"
        )
        icon_box.setPixmap(get_icon(icon_name, accent_color, 20).pixmap(20, 20))
        layout.addWidget(icon_box)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        self.label_widget = QLabel(label)
        self.label_widget.setObjectName("StatLabel")
        text_col.addWidget(self.label_widget)

        self.value_widget = QLabel(value)
        self.value_widget.setObjectName("StatValue")
        text_col.addWidget(self.value_widget)

        self.subtitle_widget = QLabel(subtitle)
        self.subtitle_widget.setObjectName("MutedText")
        self.subtitle_widget.setVisible(bool(subtitle))
        text_col.addWidget(self.subtitle_widget)

        layout.addLayout(text_col, 1)

    def set_value(self, value: str, subtitle: str | None = None):
        """Update the displayed metric value and optional subtitle."""
        self.value_widget.setText(value)
        if subtitle is not None:
            self.subtitle_widget.setText(subtitle)
            self.subtitle_widget.setVisible(bool(subtitle))
