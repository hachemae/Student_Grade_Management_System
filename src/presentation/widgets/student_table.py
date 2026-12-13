"""Student table widget with unified design system."""

from typing import List, Optional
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
)
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QColor

from src.common.constants import TABLE_ROW_HEIGHT
from src.domain.grading.grading_enums import StudentStatus
from src.infrastructure.database.models import StudentModel
from src.presentation.components import EmptyState, PageHeader
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


STATUS_COLORS = {
    "ACTIVE": Colors.SUCCESS,
    "INACTIVE": Colors.TEXT_SECONDARY,
    "GRADUATED": Colors.SECONDARY_BLUE,
    "WITHDRAWN": Colors.DANGER,
}


class StudentTableWidget(QWidget):
    """Widget displaying student list in a searchable, filterable table."""

    student_selected = Signal(StudentModel)
    edit_requested = Signal(StudentModel)
    delete_requested = Signal(StudentModel)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._students: List[StudentModel] = []
        self._create_ui()

    def _create_ui(self):
        """Create the table UI."""
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Page header
        self.header = PageHeader(
            "Students",
            "Manage enrolled student records, academic programs, and status",
        )
        self.add_button = QPushButton("Add Student")
        self.add_button.setProperty("variant", "primary")
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setIcon(get_icon("user-plus", Colors.SURFACE, 16))
        self.add_button.setIconSize(QSize(16, 16))
        self.header.add_action_widget(self.add_button)
        root.addWidget(self.header)

        # Body container
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 24)
        body_layout.setSpacing(16)

        # Surface card wrapping toolbar + table + footer
        card = QFrame()
        card.setObjectName("SurfaceCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(14)

        # Toolbar: search + status filter + row actions
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setMinimumWidth(260)
        self.search_input.setMaximumWidth(340)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.addAction(
            get_icon("search", Colors.TEXT_SECONDARY, 16), QLineEdit.LeadingPosition
        )
        self.search_input.textChanged.connect(self._apply_filters)
        toolbar.addWidget(self.search_input)

        self.status_filter = QComboBox()
        self.status_filter.addItem("All Statuses", "")
        for status in StudentStatus:
            self.status_filter.addItem(status.value.title(), status.value)
        self.status_filter.setMinimumWidth(140)
        self.status_filter.currentIndexChanged.connect(self._apply_filters)
        toolbar.addWidget(self.status_filter)

        toolbar.addStretch()

        self.edit_button = QPushButton("Edit")
        self.edit_button.setProperty("variant", "secondary")
        self.edit_button.setCursor(Qt.PointingHandCursor)
        self.edit_button.setIcon(get_icon("pencil", Colors.TEXT_PRIMARY, 16))
        self.edit_button.setIconSize(QSize(16, 16))
        self.edit_button.setEnabled(False)
        self.edit_button.clicked.connect(self._on_edit_clicked)
        toolbar.addWidget(self.edit_button)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setCursor(Qt.PointingHandCursor)
        self.delete_button.setIcon(get_icon("trash-2", Colors.DANGER, 16))
        self.delete_button.setIconSize(QSize(16, 16))
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_clicked)
        toolbar.addWidget(self.delete_button)

        card_layout.addLayout(toolbar)

        # Stacked table / empty state
        self.content_stack = QStackedWidget()

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Student ID", "Last Name", "First Name", "Course", "Year", "Status"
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
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)

        self.table.setColumnHidden(0, True)
        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.itemDoubleClicked.connect(self._on_double_click)

        self.empty_state = EmptyState(
            "users",
            "No Students Found",
            "Add your first student record to begin managing enrollment and grades.",
            action_text="Add Student",
            action_icon="user-plus",
        )
        if self.empty_state.action_button:
            self.empty_state.action_button.clicked.connect(self.add_button.click)

        self.content_stack.addWidget(self.table)
        self.content_stack.addWidget(self.empty_state)
        card_layout.addWidget(self.content_stack, 1)

        # Footer info
        footer = QHBoxLayout()
        self.info_label = QLabel("Total Students: 0")
        self.info_label.setObjectName("MutedText")
        footer.addWidget(self.info_label)
        footer.addStretch()

        hint_label = QLabel("Double-click a row to edit")
        hint_label.setObjectName("MutedText")
        footer.addWidget(hint_label)
        card_layout.addLayout(footer)

        body_layout.addWidget(card, 1)
        root.addWidget(body, 1)

    def set_students(self, students: List[StudentModel]):
        """Set the list of students to display."""
        self._students = students
        self._populate_table()
        self._apply_filters()

    def _populate_table(self):
        """Populate table with student data."""
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        for student in self._students:
            row = self.table.rowCount()
            self.table.insertRow(row)

            id_item = QTableWidgetItem()
            id_item.setData(Qt.UserRole, student.id)
            id_item.setText(str(student.id))
            self.table.setItem(row, 0, id_item)

            self.table.setItem(row, 1, QTableWidgetItem(student.student_id_num))
            self.table.setItem(row, 2, QTableWidgetItem(student.last_name))
            self.table.setItem(row, 3, QTableWidgetItem(student.first_name))
            self.table.setItem(row, 4, QTableWidgetItem(student.course or "—"))

            year_text = str(student.year_level) if student.year_level else "—"
            self.table.setItem(row, 5, QTableWidgetItem(year_text))

            status_item = QTableWidgetItem(student.status)
            status_color = STATUS_COLORS.get(student.status, Colors.TEXT_PRIMARY)
            status_item.setForeground(QColor(status_color))
            self.table.setItem(row, 6, status_item)

        self.table.setSortingEnabled(True)

    def _apply_filters(self):
        """Filter visible rows by search text and selected status."""
        search_text = self.search_input.text().strip().lower()
        status_value = self.status_filter.currentData() or ""

        visible_count = 0
        for row in range(self.table.rowCount()):
            matches_search = not search_text
            if search_text:
                for col in range(1, self.table.columnCount()):
                    item = self.table.item(row, col)
                    if item and search_text in item.text().lower():
                        matches_search = True
                        break

            status_item = self.table.item(row, 6)
            matches_status = (
                not status_value or (status_item and status_item.text() == status_value)
            )

            show = matches_search and matches_status
            self.table.setRowHidden(row, not show)
            if show:
                visible_count += 1

        total = len(self._students)
        if total == 0:
            self.empty_state.set_message(
                "No Students Found",
                "Add your first student record to begin managing enrollment and grades.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(True)
            self.content_stack.setCurrentWidget(self.empty_state)
        elif visible_count == 0:
            self.empty_state.set_message(
                "No Matching Students",
                "Try adjusting your search query or status filter.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(False)
            self.content_stack.setCurrentWidget(self.empty_state)
        else:
            self.content_stack.setCurrentWidget(self.table)

        self._update_info_label(visible_count, total)

    def _update_info_label(self, visible: int = 0, total: int = 0):
        """Update the info label with student count."""
        if visible == total:
            self.info_label.setText(f"Total Students: {total}")
        else:
            self.info_label.setText(f"Showing {visible} of {total} students")

    def _on_selection_changed(self):
        """Handle table selection change."""
        has_selection = len(self.table.selectedItems()) > 0
        self.edit_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)

        if has_selection:
            student = self._get_selected_student()
            if student:
                self.student_selected.emit(student)

    def _on_double_click(self, item):
        """Handle double-click on table item."""
        student = self._get_selected_student()
        if student:
            self.edit_requested.emit(student)

    def _on_edit_clicked(self):
        """Handle edit button click."""
        student = self._get_selected_student()
        if student:
            self.edit_requested.emit(student)

    def _on_delete_clicked(self):
        """Handle delete button click."""
        student = self._get_selected_student()
        if student:
            self.delete_requested.emit(student)

    def _get_selected_student(self) -> Optional[StudentModel]:
        """Get the currently selected student."""
        selected_rows = self.table.selectedIndexes()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        student_id = self.table.item(row, 0).data(Qt.UserRole)

        for student in self._students:
            if student.id == student_id:
                return student

        return None

    def get_search_text(self) -> str:
        """Get current search text."""
        return self.search_input.text()

    def clear_selection(self):
        """Clear table selection."""
        self.table.clearSelection()

    def refresh(self):
        """Refresh the table display."""
        self._populate_table()
        self._apply_filters()
