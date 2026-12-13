"""Subjects management widget."""

from typing import List, Optional
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLineEdit,
    QLabel,
    QHeaderView,
    QFrame,
    QStackedWidget,
    QMessageBox,
)

from src.application.subject_service import SubjectService
from src.common.constants import TABLE_ROW_HEIGHT
from src.common.exceptions import DatabaseError, DuplicateError, ValidationError
from src.common.logger import logger
from src.infrastructure.database.connection import get_db_manager
from src.infrastructure.database.models import SubjectModel
from src.presentation.components import EmptyState, PageHeader
from src.presentation.dialogs.subject_dialog import SubjectDialog
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


class SubjectsWidget(QWidget):
    """Widget for managing academic subjects and credit units."""

    subjects_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._subjects: List[SubjectModel] = []
        self._create_ui()
        self.refresh()

    def _create_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = PageHeader(
            "Subjects",
            "Configure academic courses, subject codes, and credit units",
        )
        self.add_button = QPushButton("Add Subject")
        self.add_button.setProperty("variant", "primary")
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setIcon(get_icon("plus", Colors.SURFACE, 16))
        self.add_button.setIconSize(QSize(16, 16))
        self.add_button.clicked.connect(self._on_add_subject)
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
        self.search_input.setMinimumWidth(260)
        self.search_input.setMaximumWidth(340)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.addAction(
            get_icon("search", Colors.TEXT_SECONDARY, 16), QLineEdit.LeadingPosition
        )
        self.search_input.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self.search_input)
        toolbar.addStretch()

        self.edit_button = QPushButton("Edit")
        self.edit_button.setProperty("variant", "secondary")
        self.edit_button.setCursor(Qt.PointingHandCursor)
        self.edit_button.setIcon(get_icon("pencil", Colors.TEXT_PRIMARY, 16))
        self.edit_button.setIconSize(QSize(16, 16))
        self.edit_button.setEnabled(False)
        self.edit_button.clicked.connect(self._on_edit_subject)
        toolbar.addWidget(self.edit_button)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setCursor(Qt.PointingHandCursor)
        self.delete_button.setIcon(get_icon("trash-2", Colors.DANGER, 16))
        self.delete_button.setIconSize(QSize(16, 16))
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_subject)
        toolbar.addWidget(self.delete_button)

        card_layout.addLayout(toolbar)

        self.content_stack = QStackedWidget()

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Code", "Subject Name", "Credits"])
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
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setColumnHidden(0, True)

        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.itemDoubleClicked.connect(lambda _: self._on_edit_subject())

        self.empty_state = EmptyState(
            "book-open",
            "No Subjects Configured",
            "Add your first subject to start recording student grades and calculating GWA.",
            action_text="Add Subject",
            action_icon="plus",
        )
        if self.empty_state.action_button:
            self.empty_state.action_button.clicked.connect(self._on_add_subject)

        self.content_stack.addWidget(self.table)
        self.content_stack.addWidget(self.empty_state)
        card_layout.addWidget(self.content_stack, 1)

        footer = QHBoxLayout()
        self.info_label = QLabel("Total Subjects: 0")
        self.info_label.setObjectName("MutedText")
        footer.addWidget(self.info_label)
        footer.addStretch()
        hint = QLabel("Double-click a row to edit")
        hint.setObjectName("MutedText")
        footer.addWidget(hint)
        card_layout.addLayout(footer)

        body_layout.addWidget(card, 1)
        root.addWidget(body, 1)

    def refresh(self):
        """Reload subjects from database."""
        try:
            with get_db_manager().session_scope() as session:
                service = SubjectService(session)
                self._subjects = service.get_all_subjects()
            self._populate_table()
            self._apply_filter()
        except DatabaseError as e:
            logger.error(f"Failed to load subjects: {e}")
            QMessageBox.critical(self, "Database Error", f"Failed to load subjects:\n{e}")

    def _populate_table(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for subj in self._subjects:
            row = self.table.rowCount()
            self.table.insertRow(row)

            id_item = QTableWidgetItem(str(subj.id))
            id_item.setData(Qt.UserRole, subj.id)
            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, QTableWidgetItem(subj.code))
            self.table.setItem(row, 2, QTableWidgetItem(subj.name))
            self.table.setItem(row, 3, QTableWidgetItem(f"{subj.credits:.1f}"))
        self.table.setSortingEnabled(True)

    def _apply_filter(self):
        query = self.search_input.text().strip().lower()
        visible = 0
        for row in range(self.table.rowCount()):
            match = not query
            if query:
                for col in (1, 2):
                    item = self.table.item(row, col)
                    if item and query in item.text().lower():
                        match = True
                        break
            self.table.setRowHidden(row, not match)
            if match:
                visible += 1

        total = len(self._subjects)
        if total == 0:
            self.empty_state.set_message(
                "No Subjects Configured",
                "Add your first subject to start recording student grades and calculating GWA.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(True)
            self.content_stack.setCurrentWidget(self.empty_state)
        elif visible == 0:
            self.empty_state.set_message(
                "No Matching Subjects",
                "Try adjusting your search query.",
            )
            if self.empty_state.action_button:
                self.empty_state.action_button.setVisible(False)
            self.content_stack.setCurrentWidget(self.empty_state)
        else:
            self.content_stack.setCurrentWidget(self.table)

        if visible == total:
            self.info_label.setText(f"Total Subjects: {total}")
        else:
            self.info_label.setText(f"Showing {visible} of {total} subjects")

    def _on_selection_changed(self):
        has_sel = len(self.table.selectedItems()) > 0
        self.edit_button.setEnabled(has_sel)
        self.delete_button.setEnabled(has_sel)

    def _get_selected_subject(self) -> Optional[SubjectModel]:
        selected = self.table.selectedIndexes()
        if not selected:
            return None
        subj_id = self.table.item(selected[0].row(), 0).data(Qt.UserRole)
        return next((s for s in self._subjects if s.id == subj_id), None)

    def _on_add_subject(self):
        dialog = SubjectDialog(parent=self)
        if dialog.exec() == SubjectDialog.Accepted:
            data = dialog.get_subject_data()
            try:
                with get_db_manager().session_scope() as session:
                    service = SubjectService(session)
                    subj = service.create_subject(
                        data["code"], data["name"], data["credits"]
                    )
                QMessageBox.information(
                    self, "Subject Added", f"Subject {subj.code} added successfully."
                )
                self.refresh()
                self.subjects_changed.emit()
            except (ValidationError, DuplicateError) as e:
                QMessageBox.warning(self, "Validation Error", str(e))
            except DatabaseError as e:
                QMessageBox.critical(self, "Database Error", str(e))

    def _on_edit_subject(self):
        subj = self._get_selected_subject()
        if not subj:
            return
        dialog = SubjectDialog(subject=subj, parent=self)
        if dialog.exec() == SubjectDialog.Accepted:
            data = dialog.get_subject_data()
            try:
                with get_db_manager().session_scope() as session:
                    service = SubjectService(session)
                    updated = service.update_subject(
                        subj.id, data["code"], data["name"], data["credits"]
                    )
                QMessageBox.information(
                    self, "Subject Updated", f"Subject {updated.code} updated successfully."
                )
                self.refresh()
                self.subjects_changed.emit()
            except (ValidationError, DuplicateError) as e:
                QMessageBox.warning(self, "Validation Error", str(e))
            except DatabaseError as e:
                QMessageBox.critical(self, "Database Error", str(e))

    def _on_delete_subject(self):
        subj = self._get_selected_subject()
        if not subj:
            return
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete subject:\n{subj.code} - {subj.name}?\n\n"
            "This will also delete all grades recorded for this subject.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            try:
                with get_db_manager().session_scope() as session:
                    service = SubjectService(session)
                    service.delete_subject(subj.id)
                self.refresh()
                self.subjects_changed.emit()
            except DatabaseError as e:
                QMessageBox.critical(self, "Database Error", str(e))
