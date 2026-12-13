"""Grade management widget."""

from typing import List, Optional
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLineEdit,
    QComboBox,
    QLabel,
    QHeaderView,
    QFrame,
    QStackedWidget,
    QMessageBox,
)

from src.application.grading_service import GradeRow, GradingService
from src.application.student_service import StudentService
from src.application.subject_service import SubjectService
from src.common.constants import TABLE_ROW_HEIGHT
from src.common.exceptions import DatabaseError, ValidationError
from src.common.logger import logger
from src.domain.grading.grading_enums import AcademicStatus
from src.infrastructure.database.connection import get_db_manager
from src.infrastructure.database.models import (
    GradingConfigurationModel,
    StudentModel,
    SubjectModel,
)
from src.presentation.components import EmptyState, PageHeader
from src.presentation.dialogs.grade_dialog import GradeDialog
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


ACADEMIC_STATUS_COLORS = {
    AcademicStatus.PASS: Colors.SUCCESS,
    AcademicStatus.CONDITIONAL: Colors.WARNING,
    AcademicStatus.FAIL: Colors.DANGER,
    AcademicStatus.INCOMPLETE: Colors.TEXT_SECONDARY,
}


class GradesWidget(QWidget):
    """Widget for entering, editing, and reviewing student grades."""

    grades_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._grades: List[GradeRow] = []
        self._students: List[StudentModel] = []
        self._subjects: List[SubjectModel] = []
        self._config: Optional[GradingConfigurationModel] = None
        self._create_ui()
        self.refresh()

    def _create_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = PageHeader(
            "Grade Management",
            "Enter and manage student subject grades with automatic pass/fail evaluation",
        )
        self.add_button = QPushButton("Enter Grade")
        self.add_button.setProperty("variant", "primary")
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setIcon(get_icon("plus", Colors.SURFACE, 16))
        self.add_button.setIconSize(QSize(16, 16))
        self.add_button.clicked.connect(self._on_add_grade)
        self.header.add_action_widget(self.add_button)
        root.addWidget(self.header)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 24)
        body_layout.setSpacing(16)

        card = QFrame()
        card.setObjectName("SurfaceCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(14)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setMinimumWidth(240)
        self.search_input.setMaximumWidth(320)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.addAction(
            get_icon("search", Colors.TEXT_SECONDARY, 16), QLineEdit.LeadingPosition
        )
        self.search_input.textChanged.connect(self._apply_filters)
        toolbar.addWidget(self.search_input)

        self.subject_filter = QComboBox()
        self.subject_filter.setMinimumWidth(180)
        self.subject_filter.currentIndexChanged.connect(self._apply_filters)
        toolbar.addWidget(self.subject_filter)

        toolbar.addStretch()

        self.edit_button = QPushButton("Edit")
        self.edit_button.setProperty("variant", "secondary")
        self.edit_button.setCursor(Qt.PointingHandCursor)
        self.edit_button.setIcon(get_icon("pencil", Colors.TEXT_PRIMARY, 16))
        self.edit_button.setIconSize(QSize(16, 16))
        self.edit_button.setEnabled(False)
        self.edit_button.clicked.connect(self._on_edit_grade)
        toolbar.addWidget(self.edit_button)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setCursor(Qt.PointingHandCursor)
        self.delete_button.setIcon(get_icon("trash-2", Colors.DANGER, 16))
        self.delete_button.setIconSize(QSize(16, 16))
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_grade)
        toolbar.addWidget(self.delete_button)

        card_layout.addLayout(toolbar)

        self.content_stack = QStackedWidget()

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Student ID", "Student Name", "Subject", "Credits", "Grade", "Remarks", "Status"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(TABLE_ROW_HEIGHT)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)
        self.table.setColumnHidden(0, True)

        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.itemDoubleClicked.connect(lambda _: self._on_edit_grade())

        self.empty_state = EmptyState(
            "clipboard-list",
            "No Grades Recorded",
            "Record grades for enrolled students and subjects to evaluate academic performance.",
            action_text="Enter Grade",
            action_icon="plus",
        )
        if self.empty_state.action_button:
            self.empty_state.action_button.clicked.connect(self._on_add_grade)

        self.content_stack.addWidget(self.table)
        self.content_stack.addWidget(self.empty_state)
        card_layout.addWidget(self.content_stack, 1)

        footer = QHBoxLayout()
        self.info_label = QLabel("Total Grades: 0")
        self.info_label.setObjectName("MutedText")
        footer.addWidget(self.info_label)
        footer.addStretch()
        self.mode_label = QLabel()
        self.mode_label.setObjectName("MutedText")
        footer.addWidget(self.mode_label)
        card_layout.addLayout(footer)

        body_layout.addWidget(card, 1)
        root.addWidget(body, 1)

    def refresh(self):
        """Reload grades, students, subjects, and active grading config."""
        try:
            with get_db_manager().session_scope() as session:
                grading_svc = GradingService(session)
                student_svc = StudentService(session)
                subject_svc = SubjectService(session)

                self._config = grading_svc.get_active_config()
                self._grades = grading_svc.get_all_grades()
                self._students = student_svc.get_all_students()
                self._subjects = subject_svc.get_all_subjects()

            self._refresh_subject_filter()
            self._populate_table()
            self._apply_filters()

            if self._config:
                self.mode_label.setText(
                    f"Active System: {self._config.name} (Passing: {self._config.passing_grade})"
                )
        except DatabaseError as e:
            logger.error(f"Failed to load grades: {e}")
            QMessageBox.critical(self, "Database Error", f"Failed to load grades:\n{e}")

    def _refresh_subject_filter(self):
        current_data = self.subject_filter.currentData()
        self.subject_filter.blockSignals(True)
        self.subject_filter.clear()
        self.subject_filter.addItem("All Subjects", "")
        for subj in self._subjects:
            self.subject_filter.addItem(f"{subj.code} — {subj.name}", subj.code)
        if current_data:
            idx = self.subject_filter.findData(current_data)
            if idx >= 0:
                self.subject_filter.setCurrentIndex(idx)
        self.subject_filter.blockSignals(False)

    def _populate_table(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        prec = self._config.rounding_precision if self._config else 2
        for g in self._grades:
            row = self.table.rowCount()
            self.table.insertRow(row)

            id_item = QTableWidgetItem(str(g.id))
            id_item.setData(Qt.UserRole, g.id)
            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, QTableWidgetItem(g.student_id_num))
            self.table.setItem(row, 2, QTableWidgetItem(g.student_name))
            self.table.setItem(row, 3, QTableWidgetItem(f"{g.subject_code} — {g.subject_name}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{g.credits:.1f}"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{g.grade_value:.{prec}f}"))
            self.table.setItem(row, 6, QTableWidgetItem(g.remarks))

            status_item = QTableWidgetItem(g.status.value)
            status_item.setForeground(
                QColor(ACADEMIC_STATUS_COLORS.get(g.status, Colors.TEXT_PRIMARY))
            )
            self.table.setItem(row, 7, status_item)
        self.table.setSortingEnabled(True)

    def _apply_filters(self):
        query = self.search_input.text().strip().lower()
        subj_code = self.subject_filter.currentData() or ""

        visible = 0
        for row in range(self.table.rowCount()):
            matches_search = not query
            if query:
                for col in (1, 2, 3):
                    item = self.table.item(row, col)
                    if item and query in item.text().lower():
                        matches_search = True
                        break

            subj_item = self.table.item(row, 3)
            matches_subj = not subj_code or (
                subj_item and subj_item.text().startswith(f"{subj_code} ")
            )

            show = matches_search and matches_subj
            self.table.setRowHidden(row, not show)
            if show:
                visible += 1

        total = len(self._grades)
        if total == 0:
            self.empty_state.set_message(
                "No Grades Recorded",
                "Record grades for enrolled students and subjects to evaluate academic performance.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(True)
            self.content_stack.setCurrentWidget(self.empty_state)
        elif visible == 0:
            self.empty_state.set_message(
                "No Matching Grades",
                "Try adjusting your search query or subject filter.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(False)
            self.content_stack.setCurrentWidget(self.empty_state)
        else:
            self.content_stack.setCurrentWidget(self.table)

        if visible == total:
            self.info_label.setText(f"Total Grades: {total}")
        else:
            self.info_label.setText(f"Showing {visible} of {total} grades")

    def _on_selection_changed(self):
        has_sel = len(self.table.selectedItems()) > 0
        self.edit_button.setEnabled(has_sel)
        self.delete_button.setEnabled(has_sel)

    def _get_selected_grade(self) -> Optional[GradeRow]:
        selected = self.table.selectedIndexes()
        if not selected:
            return None
        grade_id = self.table.item(selected[0].row(), 0).data(Qt.UserRole)
        return next((g for g in self._grades if g.id == grade_id), None)

    def _on_add_grade(self):
        if not self._students:
            QMessageBox.information(
                self,
                "Students Required",
                "Please add at least one student before entering grades.",
            )
            return
        if not self._subjects:
            QMessageBox.information(
                self,
                "Subjects Required",
                "Please add at least one subject before entering grades.",
            )
            return

        dialog = GradeDialog(
            self._students, self._subjects, self._config, parent=self
        )
        if dialog.exec() == GradeDialog.Accepted:
            data = dialog.get_grade_data()
            try:
                with get_db_manager().session_scope() as session:
                    service = GradingService(session)
                    service.upsert_grade(
                        data["student_id"],
                        data["subject_id"],
                        data["grade_value"],
                        data["notes"],
                    )
                self.refresh()
                self.grades_changed.emit()
            except (ValidationError, DatabaseError) as e:
                QMessageBox.warning(self, "Error", str(e))

    def _on_edit_grade(self):
        grade = self._get_selected_grade()
        if not grade:
            return
        dialog = GradeDialog(
            self._students,
            self._subjects,
            self._config,
            selected_student_id=grade.student_id,
            selected_subject_id=grade.subject_id,
            initial_grade=grade.grade_value,
            initial_notes=grade.notes,
            parent=self,
        )
        if dialog.exec() == GradeDialog.Accepted:
            data = dialog.get_grade_data()
            try:
                with get_db_manager().session_scope() as session:
                    service = GradingService(session)
                    service.upsert_grade(
                        data["student_id"],
                        data["subject_id"],
                        data["grade_value"],
                        data["notes"],
                    )
                self.refresh()
                self.grades_changed.emit()
            except (ValidationError, DatabaseError) as e:
                QMessageBox.warning(self, "Error", str(e))

    def _on_delete_grade(self):
        grade = self._get_selected_grade()
        if not grade:
            return
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete grade {grade.grade_value} for {grade.student_name} in {grade.subject_code}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            try:
                with get_db_manager().session_scope() as session:
                    service = GradingService(session)
                    service.delete_grade(grade.id)
                self.refresh()
                self.grades_changed.emit()
            except DatabaseError as e:
                QMessageBox.critical(self, "Database Error", str(e))
