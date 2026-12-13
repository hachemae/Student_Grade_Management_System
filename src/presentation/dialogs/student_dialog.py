"""Student add/edit dialog with subject registration and clean form layout."""

from typing import List, Optional
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QComboBox,
    QPushButton,
    QLabel,
    QFrame,
    QListWidget,
    QListWidgetItem,
)
from PySide6.QtCore import Qt, QSize

from src.infrastructure.database.models import StudentModel, SubjectModel
from src.domain.grading.grading_enums import StudentStatus
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class StudentDialog(QDialog):
    """Dialog for adding or editing a student and registering their subjects."""

    def __init__(
        self,
        student: Optional[StudentModel] = None,
        subjects: Optional[List[SubjectModel]] = None,
        registered_subject_ids: Optional[List[int]] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.student = student
        self.subjects = subjects or []
        self.registered_subject_ids = set(registered_subject_ids or [])
        self.is_edit_mode = student is not None

        self.setWindowTitle("Edit Student" if self.is_edit_mode else "Add Student")
        self.setMinimumWidth(500)
        self.setModal(True)

        self._create_ui()
        self._load_data()

    def _create_ui(self):
        """Create the dialog UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        title = QLabel("Edit Student Record" if self.is_edit_mode else "Add New Student")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)

        # Inline validation error banner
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

        # Form card
        form_card = QFrame()
        form_card.setObjectName("SurfaceCard")
        form_layout = QFormLayout(form_card)
        form_layout.setContentsMargins(18, 18, 18, 18)
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.student_id_input = QLineEdit()
        self.student_id_input.setMaxLength(50)
        self.student_id_input.textChanged.connect(self._clear_error)
        form_layout.addRow("Student ID:", self.student_id_input)

        self.first_name_input = QLineEdit()
        self.first_name_input.setMaxLength(100)
        self.first_name_input.textChanged.connect(self._clear_error)
        form_layout.addRow("First Name:", self.first_name_input)

        self.last_name_input = QLineEdit()
        self.last_name_input.setMaxLength(100)
        self.last_name_input.textChanged.connect(self._clear_error)
        form_layout.addRow("Last Name:", self.last_name_input)

        self.course_input = QLineEdit()
        self.course_input.setMaxLength(100)
        form_layout.addRow("Course / Program:", self.course_input)

        self.year_level_input = QSpinBox()
        self.year_level_input.setMinimum(0)
        self.year_level_input.setMaximum(6)
        self.year_level_input.setValue(1)
        self.year_level_input.setSpecialValueText("Not specified")
        form_layout.addRow("Year Level:", self.year_level_input)

        self.status_input = QComboBox()
        self.status_input.addItems([
            StudentStatus.ACTIVE.value,
            StudentStatus.INACTIVE.value,
            StudentStatus.GRADUATED.value,
            StudentStatus.WITHDRAWN.value,
        ])
        form_layout.addRow("Status:", self.status_input)

        layout.addWidget(form_card)

        # Subject registration card
        subj_card = QFrame()
        subj_card.setObjectName("SurfaceCard")
        subj_layout = QVBoxLayout(subj_card)
        subj_layout.setContentsMargins(18, 14, 18, 14)
        subj_layout.setSpacing(8)

        subj_label = QLabel("Register Subjects")
        subj_label.setObjectName("SectionTitle")
        subj_layout.addWidget(subj_label)

        self.subjects_list = QListWidget()
        self.subjects_list.setMaximumHeight(130)
        self.subjects_list.setStyleSheet(
            f"QListWidget {{ border: 1px solid {Colors.BORDER}; border-radius: 6px; "
            f"background-color: {Colors.SURFACE}; padding: 4px; }}"
        )
        if self.subjects:
            for subj in self.subjects:
                item = QListWidgetItem(
                    f"{subj.code} — {subj.name} ({subj.credits:.1f} units)"
                )
                item.setData(Qt.UserRole, subj.id)
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(
                    Qt.Checked if subj.id in self.registered_subject_ids else Qt.Unchecked
                )
                self.subjects_list.addItem(item)
        else:
            empty_item = QListWidgetItem("No subjects available yet. Add subjects in the Subjects tab.")
            empty_item.setFlags(Qt.NoItemFlags)
            self.subjects_list.addItem(empty_item)

        subj_layout.addWidget(self.subjects_list)
        layout.addWidget(subj_card)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch()

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setProperty("variant", "secondary")
        self.cancel_button.setCursor(Qt.PointingHandCursor)
        self.cancel_button.setIcon(get_icon("x", Colors.TEXT_PRIMARY, 16))
        self.cancel_button.setIconSize(QSize(16, 16))
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        self.save_button = QPushButton("Save Student")
        self.save_button.setProperty("variant", "primary")
        self.save_button.setDefault(True)
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.setIcon(get_icon("check", Colors.SURFACE, 16))
        self.save_button.setIconSize(QSize(16, 16))
        self.save_button.clicked.connect(self._on_save)
        button_layout.addWidget(self.save_button)

        layout.addLayout(button_layout)

    def _clear_error(self):
        if self.error_banner.isVisible():
            self.error_banner.setVisible(False)

    def _show_error(self, message: str, widget):
        self.error_label.setText(message)
        self.error_banner.setVisible(True)
        widget.setFocus()

    def _load_data(self):
        if self.student:
            self.student_id_input.setText(self.student.student_id_num)
            self.first_name_input.setText(self.student.first_name)
            self.last_name_input.setText(self.student.last_name)
            self.course_input.setText(self.student.course or "")

            if self.student.year_level:
                self.year_level_input.setValue(self.student.year_level)
            else:
                self.year_level_input.setValue(0)

            self.status_input.setCurrentText(self.student.status)

    def _on_save(self):
        if not self.student_id_input.text().strip():
            self._show_error("Student ID is required.", self.student_id_input)
            return

        if not self.first_name_input.text().strip():
            self._show_error("First name is required.", self.first_name_input)
            return

        if not self.last_name_input.text().strip():
            self._show_error("Last name is required.", self.last_name_input)
            return

        self.accept()

    def get_student_data(self) -> dict:
        """Get student data and selected subject IDs from form."""
        year_level = self.year_level_input.value()
        selected_subjects: List[int] = []
        for idx in range(self.subjects_list.count()):
            item = self.subjects_list.item(idx)
            subj_id = item.data(Qt.UserRole)
            if subj_id is not None and item.checkState() == Qt.Checked:
                selected_subjects.append(subj_id)

        return {
            "student_id_num": self.student_id_input.text().strip(),
            "first_name": self.first_name_input.text().strip(),
            "last_name": self.last_name_input.text().strip(),
            "course": self.course_input.text().strip() or None,
            "year_level": year_level if year_level > 0 else None,
            "status": self.status_input.currentText(),
            "subject_ids": selected_subjects,
        }
