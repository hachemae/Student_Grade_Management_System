"""Grade entry/edit dialog."""

from decimal import Decimal
from typing import List, Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QComboBox,
    QDoubleSpinBox,
    QLineEdit,
    QPushButton,
    QLabel,
    QFrame,
)

from src.application.grading_service import describe_grade
from src.domain.grading.grading_enums import GradingMode
from src.infrastructure.database.models import (
    GradingConfigurationModel,
    StudentModel,
    SubjectModel,
)
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class GradeDialog(QDialog):
    """Dialog for recording or updating a student's grade in a subject."""

    def __init__(
        self,
        students: List[StudentModel],
        subjects: List[SubjectModel],
        config: GradingConfigurationModel,
        selected_student_id: Optional[int] = None,
        selected_subject_id: Optional[int] = None,
        initial_grade: Optional[Decimal] = None,
        initial_notes: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.students = students
        self.subjects = subjects
        self.config = config
        self.is_edit_mode = initial_grade is not None

        self.setWindowTitle("Edit Grade" if self.is_edit_mode else "Enter Grade")
        self.setMinimumWidth(480)
        self.setModal(True)

        self._create_ui()
        self._populate(selected_student_id, selected_subject_id, initial_grade, initial_notes)

    def _create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Edit Recorded Grade" if self.is_edit_mode else "Record Student Grade")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            f"Active Grading System: {self.config.name} "
            f"(Range: {self.config.min_grade} – {self.config.max_grade}, "
            f"Passing: {self.config.passing_grade})"
        )
        subtitle.setObjectName("MutedText")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        form_card = QFrame()
        form_card.setObjectName("SurfaceCard")
        form_layout = QFormLayout(form_card)
        form_layout.setContentsMargins(18, 18, 18, 18)
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.student_combo = QComboBox()
        for s in self.students:
            self.student_combo.addItem(
                f"{s.student_id_num} — {s.last_name}, {s.first_name}", s.id
            )
        if self.is_edit_mode:
            self.student_combo.setEnabled(False)
        form_layout.addRow("Student:", self.student_combo)

        self.subject_combo = QComboBox()
        for subj in self.subjects:
            self.subject_combo.addItem(f"{subj.code} — {subj.name}", subj.id)
        if self.is_edit_mode:
            self.subject_combo.setEnabled(False)
        form_layout.addRow("Subject:", self.subject_combo)

        self.grade_input = QDoubleSpinBox()
        self.grade_input.setRange(float(self.config.min_grade), float(self.config.max_grade))
        self.grade_input.setDecimals(self.config.rounding_precision)
        self.grade_input.setSingleStep(float(self.config.grade_increment))
        self.grade_input.setValue(float(self.config.passing_grade))
        self.grade_input.valueChanged.connect(self._update_remarks_preview)
        form_layout.addRow("Grade Value:", self.grade_input)

        self.remarks_preview = QLabel()
        self.remarks_preview.setObjectName("MutedText")
        form_layout.addRow("Equivalent / Remarks:", self.remarks_preview)

        self.notes_input = QLineEdit()
        self.notes_input.setMaxLength(200)
        form_layout.addRow("Notes:", self.notes_input)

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

        self.save_button = QPushButton("Save Grade")
        self.save_button.setProperty("variant", "primary")
        self.save_button.setDefault(True)
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.setIcon(get_icon("check", Colors.SURFACE, 16))
        self.save_button.setIconSize(QSize(16, 16))
        self.save_button.clicked.connect(self.accept)
        btn_layout.addWidget(self.save_button)

        layout.addLayout(btn_layout)

    def _populate(
        self,
        selected_student_id: Optional[int],
        selected_subject_id: Optional[int],
        initial_grade: Optional[Decimal],
        initial_notes: str,
    ):
        if selected_student_id is not None:
            idx = self.student_combo.findData(selected_student_id)
            if idx >= 0:
                self.student_combo.setCurrentIndex(idx)
        if selected_subject_id is not None:
            idx = self.subject_combo.findData(selected_subject_id)
            if idx >= 0:
                self.subject_combo.setCurrentIndex(idx)
        if initial_grade is not None:
            self.grade_input.setValue(float(initial_grade))
        if initial_notes:
            self.notes_input.setText(initial_notes)
        self._update_remarks_preview()

    def _update_remarks_preview(self):
        val = Decimal(f"{self.grade_input.value():.{self.config.rounding_precision}f}")
        remark = describe_grade(
            val,
            self.config.grading_mode,
            self.config.passing_grade,
            self.config.conditional_grade,
        )
        self.remarks_preview.setText(remark)

    def get_grade_data(self) -> dict:
        prec = self.config.rounding_precision
        return {
            "student_id": self.student_combo.currentData(),
            "subject_id": self.subject_combo.currentData(),
            "grade_value": Decimal(f"{self.grade_input.value():.{prec}f}"),
            "notes": self.notes_input.text().strip() or None,
        }
