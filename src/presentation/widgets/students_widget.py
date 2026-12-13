"""Main students management widget."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox
from PySide6.QtCore import Signal

from src.application.grading_service import GradingService
from src.application.student_service import StudentService
from src.application.subject_service import SubjectService
from src.common.exceptions import ValidationError, DuplicateError, DatabaseError
from src.common.logger import logger
from src.infrastructure.database.connection import get_db_manager
from src.presentation.dialogs.student_dialog import StudentDialog
from src.presentation.widgets.student_table import StudentTableWidget


class StudentsWidget(QWidget):
    """Main widget for student management."""

    students_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._create_ui()
        self._load_students()

    def _create_ui(self):
        """Create the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.student_table = StudentTableWidget()
        self.student_table.add_button.clicked.connect(self._on_add_student)
        self.student_table.edit_requested.connect(self._on_edit_student)
        self.student_table.delete_requested.connect(self._on_delete_student)

        layout.addWidget(self.student_table)

    def _load_students(self):
        """Load students from database."""
        try:
            with get_db_manager().session_scope() as session:
                service = StudentService(session)
                students = service.get_all_students()
            self.student_table.set_students(students)
            logger.info(f"Loaded {len(students)} students")
        except DatabaseError as e:
            logger.error(f"Failed to load students: {e}")
            QMessageBox.critical(
                self,
                "Database Error",
                f"Failed to load students:\n{str(e)}",
            )

    def _on_add_student(self):
        """Handle add student button."""
        with get_db_manager().session_scope() as session:
            subjects = SubjectService(session).get_all_subjects()

        dialog = StudentDialog(subjects=subjects, parent=self)
        if dialog.exec() == StudentDialog.Accepted:
            data = dialog.get_student_data()
            self._save_student(data)

    def _on_edit_student(self, student):
        """Handle edit student request."""
        with get_db_manager().session_scope() as session:
            subjects = SubjectService(session).get_all_subjects()
            registered = GradingService(session).get_student_registered_subject_ids(
                student.id
            )

        dialog = StudentDialog(
            student=student,
            subjects=subjects,
            registered_subject_ids=registered,
            parent=self,
        )
        if dialog.exec() == StudentDialog.Accepted:
            data = dialog.get_student_data()
            self._update_student(student.id, data)

    def _on_delete_student(self, student):
        """Handle delete student request with confirmation."""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete student:\n"
            f"{student.student_id_num} - {student.first_name} {student.last_name}?\n\n"
            f"This will also delete all associated grades and cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                with get_db_manager().session_scope() as session:
                    service = StudentService(session)
                    deleted = service.delete_student(student.id)

                if deleted:
                    QMessageBox.information(
                        self,
                        "Student Deleted",
                        "Student deleted successfully.",
                    )
                    self._load_students()
                    self.students_changed.emit()
                else:
                    QMessageBox.warning(
                        self,
                        "Not Found",
                        "Student not found.",
                    )
            except DatabaseError as e:
                logger.error(f"Failed to delete student: {e}")
                QMessageBox.critical(
                    self,
                    "Database Error",
                    f"Failed to delete student:\n{str(e)}",
                )

    def _save_student(self, data: dict):
        """Save a new student and register selected subjects."""
        try:
            with get_db_manager().session_scope() as session:
                service = StudentService(session)
                student = service.create_student(
                    student_id_num=data["student_id_num"],
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    course=data["course"],
                    year_level=data["year_level"],
                    status=data["status"],
                )
                if data.get("subject_ids"):
                    GradingService(session).set_student_subjects(
                        student.id, data["subject_ids"]
                    )
            QMessageBox.information(
                self,
                "Student Added",
                f"Student {student.student_id_num} added successfully.",
            )
            self._load_students()
            self.students_changed.emit()
        except ValidationError as e:
            QMessageBox.warning(self, "Validation Error", str(e))
        except DuplicateError as e:
            QMessageBox.warning(self, "Duplicate Student ID", str(e))
        except DatabaseError as e:
            logger.error(f"Failed to save student: {e}")
            QMessageBox.critical(
                self,
                "Database Error",
                f"Failed to save student:\n{str(e)}",
            )

    def _update_student(self, student_id: int, data: dict):
        """Update an existing student and subject registrations."""
        try:
            with get_db_manager().session_scope() as session:
                service = StudentService(session)
                student = service.update_student(
                    student_id=student_id,
                    student_id_num=data["student_id_num"],
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    course=data["course"],
                    year_level=data["year_level"],
                    status=data["status"],
                )
                GradingService(session).set_student_subjects(
                    student.id, data.get("subject_ids", [])
                )
            QMessageBox.information(
                self,
                "Student Updated",
                f"Student {student.student_id_num} updated successfully.",
            )
            self._load_students()
            self.students_changed.emit()
        except ValidationError as e:
            QMessageBox.warning(self, "Validation Error", str(e))
        except DuplicateError as e:
            QMessageBox.warning(self, "Duplicate Student ID", str(e))
        except DatabaseError as e:
            logger.error(f"Failed to update student: {e}")
            QMessageBox.critical(
                self,
                "Database Error",
                f"Failed to update student:\n{str(e)}",
            )

    def refresh(self):
        """Refresh the student list."""
        self._load_students()
