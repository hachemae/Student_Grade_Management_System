"""Subject add/edit dialog."""

from decimal import Decimal
from typing import Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QDoubleSpinBox,
    QPushButton,
    QLabel,
    QFrame,
)

from src.infrastructure.database.models import SubjectModel
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class SubjectDialog(QDialog):
    """Dialog for adding or editing a subject."""

    def __init__(self, subject: Optional[SubjectModel] = None, parent=None):
        super().__init__(parent)
        self.subject = subject
        self.is_edit_mode = subject is not None

        self.setWindowTitle("Edit Subject" if self.is_edit_mode else "Add Subject")
        self.setMinimumWidth(460)
        self.setModal(True)

        self._create_ui()
        self._load_data()

    def _create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Edit Subject" if self.is_edit_mode else "Add New Subject")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)

        self.error_banner = QFrame()
        self.error_banner.setObjectName("ErrorBanner")
        self.error_banner.setVisible(False)
        err_layout = QHBoxLayout(self.error_banner)
        err_layout.setContentsMargins(12, 8, 12, 8)
        err_layout.setSpacing(8)
        err_icon = QLabel()
        err_icon.setPixmap(get_icon("info", Colors.DANGER, 16).pixmap(16, 16))
        err_layout.addWidget(err_icon)
        self.error_label = QLabel()
        self.error_label.setObjectName("ErrorBannerText")
        self.error_label.setWordWrap(True)
        err_layout.addWidget(self.error_label, 1)
        layout.addWidget(self.error_banner)

        form_card = QFrame()
        form_card.setObjectName("SurfaceCard")
        form_layout = QFormLayout(form_card)
        form_layout.setContentsMargins(18, 18, 18, 18)
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.code_input = QLineEdit()
        self.code_input.setMaxLength(20)
        self.code_input.textChanged.connect(self._clear_error)
        form_layout.addRow("Subject Code:", self.code_input)

        self.name_input = QLineEdit()
        self.name_input.setMaxLength(200)
        self.name_input.textChanged.connect(self._clear_error)
        form_layout.addRow("Subject Name:", self.name_input)

        self.credits_input = QDoubleSpinBox()
        self.credits_input.setRange(0.5, 10.0)
        self.credits_input.setSingleStep(0.5)
        self.credits_input.setDecimals(1)
        self.credits_input.setValue(3.0)
        form_layout.addRow("Credit Units:", self.credits_input)

        layout.addWidget(form_card)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setProperty("variant", "secondary")
        self.cancel_button.setCursor(Qt.PointingHandCursor)
        self.cancel_button.setIcon(get_icon("x", Colors.TEXT_PRIMARY, 16))
        self.cancel_button.setIconSize(QSize(16, 16))
        self.cancel_button.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_button)

        self.save_button = QPushButton("Save Subject")
        self.save_button.setProperty("variant", "primary")
        self.save_button.setDefault(True)
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.setIcon(get_icon("check", Colors.SURFACE, 16))
        self.save_button.setIconSize(QSize(16, 16))
        self.save_button.clicked.connect(self._on_save)
        btn_layout.addWidget(self.save_button)

        layout.addLayout(btn_layout)

    def _clear_error(self):
        if self.error_banner.isVisible():
            self.error_banner.setVisible(False)

    def _show_error(self, message: str, widget):
        self.error_label.setText(message)
        self.error_banner.setVisible(True)
        widget.setFocus()

    def _load_data(self):
        if self.subject:
            self.code_input.setText(self.subject.code)
            self.name_input.setText(self.subject.name)
            self.credits_input.setValue(float(self.subject.credits))

    def _on_save(self):
        if not self.code_input.text().strip():
            self._show_error("Subject code is required.", self.code_input)
            return
        if not self.name_input.text().strip():
            self._show_error("Subject name is required.", self.name_input)
            return
        self.accept()

    def get_subject_data(self) -> dict:
        return {
            "code": self.code_input.text().strip().upper(),
            "name": self.name_input.text().strip(),
            "credits": Decimal(f"{self.credits_input.value():.1f}"),
        }
