"""Consistent page header component."""

from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QWidget


class PageHeader(QFrame):
    """Top header bar for application pages with title, subtitle, and actions."""

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("PageHeader")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(16)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("PageTitle")
        text_col.addWidget(self.title_label)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("PageSubtitle")
        self.subtitle_label.setVisible(bool(subtitle))
        text_col.addWidget(self.subtitle_label)

        layout.addLayout(text_col, 1)

        self._actions_layout = QHBoxLayout()
        self._actions_layout.setSpacing(10)
        layout.addLayout(self._actions_layout)

    def add_action_widget(self, widget: QWidget):
        """Add an action button or control to the right side of the header."""
        self._actions_layout.addWidget(widget)
