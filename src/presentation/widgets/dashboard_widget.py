"""Administrative dashboard widget displaying real database metrics."""

from collections import Counter
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QStackedWidget,
)
from PySide6.QtGui import QColor

from src.application.grading_service import GradingService
from src.application.student_service import StudentService
from src.application.subject_service import SubjectService
from src.common.constants import TABLE_ROW_HEIGHT
from src.common.exceptions import DatabaseError
from src.common.logger import logger
from src.domain.grading.grading_enums import AcademicStatus
from src.infrastructure.database.connection import get_db_manager
from src.presentation.components import EmptyState, PageHeader, StatCard
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


STATUS_COLORS = {
    "ACTIVE": Colors.SUCCESS,
    "INACTIVE": Colors.TEXT_SECONDARY,
    "GRADUATED": Colors.SECONDARY_BLUE,
    "WITHDRAWN": Colors.DANGER,
}


class DashboardWidget(QWidget):
    """Dashboard overview backed by real database records."""

    add_student_requested = Signal()
    add_subject_requested = Signal()
    enter_grade_requested = Signal()
    view_students_requested = Signal()
    view_reports_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._create_ui()
        self.refresh()

    def _create_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = PageHeader(
            "Dashboard",
            "Overview of student enrollment, subjects, and academic performance",
        )

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setProperty("variant", "secondary")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setIcon(get_icon("refresh-cw", Colors.TEXT_PRIMARY, 16))
        self.refresh_btn.setIconSize(QSize(16, 16))
        self.refresh_btn.clicked.connect(self.refresh)
        self.header.add_action_widget(self.refresh_btn)

        self.add_student_btn = QPushButton("Add Student")
        self.add_student_btn.setProperty("variant", "primary")
        self.add_student_btn.setCursor(Qt.PointingHandCursor)
        self.add_student_btn.setIcon(get_icon("user-plus", Colors.SURFACE, 16))
        self.add_student_btn.setIconSize(QSize(16, 16))
        self.add_student_btn.clicked.connect(self.add_student_requested.emit)
        self.header.add_action_widget(self.add_student_btn)

        root.addWidget(self.header)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 24)
        body_layout.setSpacing(20)

        # Metric cards row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)

        self.card_total_students = StatCard(
            "Total Students", "0", "users", Colors.PRIMARY_NAVY, Colors.SECONDARY_BLUE_SOFT
        )
        self.card_subjects = StatCard(
            "Subjects", "0", "book-open", Colors.SECONDARY_BLUE, Colors.SECONDARY_BLUE_SOFT
        )
        self.card_passing = StatCard(
            "Passing Students", "0", "graduation-cap", Colors.SUCCESS, Colors.SUCCESS_SOFT
        )
        self.card_failing = StatCard(
            "Failing / Conditional", "0", "clipboard-list", Colors.DANGER, Colors.DANGER_SOFT
        )

        stats_row.addWidget(self.card_total_students)
        stats_row.addWidget(self.card_subjects)
        stats_row.addWidget(self.card_passing)
        stats_row.addWidget(self.card_failing)
        body_layout.addLayout(stats_row)

        # Main two-column content area
        columns = QHBoxLayout()
        columns.setSpacing(16)

        # Left column: Recent Students
        recent_card = QFrame()
        recent_card.setObjectName("SurfaceCard")
        recent_layout = QVBoxLayout(recent_card)
        recent_layout.setContentsMargins(20, 18, 20, 18)
        recent_layout.setSpacing(12)

        recent_top = QHBoxLayout()
        recent_title = QLabel("Recent Student Records")
        recent_title.setObjectName("SectionTitle")
        recent_top.addWidget(recent_title)
        recent_top.addStretch()

        self.view_all_btn = QPushButton("View All Students")
        self.view_all_btn.setProperty("variant", "secondary")
        self.view_all_btn.setCursor(Qt.PointingHandCursor)
        self.view_all_btn.clicked.connect(self.view_students_requested.emit)
        recent_top.addWidget(self.view_all_btn)
        recent_layout.addLayout(recent_top)

        self.recent_stack = QStackedWidget()

        self.recent_table = QTableWidget()
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(
            ["Student ID", "Full Name", "Course", "Year", "Status"]
        )
        self.recent_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.recent_table.setSelectionMode(QTableWidget.SingleSelection)
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.verticalHeader().setDefaultSectionSize(TABLE_ROW_HEIGHT)

        header = self.recent_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        self.recent_empty = EmptyState(
            "users",
            "No Students Enrolled Yet",
            "Add your first student record to start tracking enrollment and grades.",
            action_text="Add Student",
            action_icon="user-plus",
        )
        if self.recent_empty.action_button:
            self.recent_empty.action_button.clicked.connect(
                self.add_student_requested.emit
            )

        self.recent_stack.addWidget(self.recent_table)
        self.recent_stack.addWidget(self.recent_empty)
        recent_layout.addWidget(self.recent_stack, 1)

        columns.addWidget(recent_card, 2)

        # Right column: Enrollment Status Summary + Quick Actions
        summary_card = QFrame()
        summary_card.setObjectName("SurfaceCard")
        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(20, 18, 20, 18)
        summary_layout.setSpacing(12)

        summary_title = QLabel("Enrollment Breakdown")
        summary_title.setObjectName("SectionTitle")
        summary_layout.addWidget(summary_title)

        summary_sub = QLabel("Live student distribution by status")
        summary_sub.setObjectName("MutedText")
        summary_layout.addWidget(summary_sub)

        self._status_rows = {}
        for status_key, label_text in [
            ("ACTIVE", "Active"),
            ("INACTIVE", "Inactive"),
            ("GRADUATED", "Graduated"),
            ("WITHDRAWN", "Withdrawn"),
        ]:
            row_widget = QFrame()
            row_widget.setStyleSheet(
                f"background-color: {Colors.SURFACE_SUBTLE}; "
                f"border: 1px solid {Colors.BORDER}; border-radius: 6px;"
            )
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(12, 9, 12, 9)

            dot = QLabel()
            dot.setFixedSize(10, 10)
            dot.setStyleSheet(
                f"background-color: {STATUS_COLORS[status_key]}; border-radius: 5px; border: none;"
            )
            row_layout.addWidget(dot)

            lbl = QLabel(label_text)
            lbl.setStyleSheet("border: none; background: transparent;")
            row_layout.addWidget(lbl)
            row_layout.addStretch()

            val = QLabel("0")
            val.setStyleSheet(
                f"font-weight: 700; color: {Colors.TEXT_PRIMARY}; border: none; background: transparent;"
            )
            row_layout.addWidget(val)

            summary_layout.addWidget(row_widget)
            self._status_rows[status_key] = val

        summary_layout.addStretch()

        highlights_label = QLabel("Grade Highlights")
        highlights_label.setObjectName("SectionTitle")
        summary_layout.addWidget(highlights_label)

        self.highlight_avg_lbl = QLabel("Class Average: —")
        self.highlight_avg_lbl.setObjectName("MutedText")
        summary_layout.addWidget(self.highlight_avg_lbl)

        self.highlight_high_lbl = QLabel("Highest Grade: —")
        self.highlight_high_lbl.setObjectName("MutedText")
        self.highlight_high_lbl.setWordWrap(True)
        summary_layout.addWidget(self.highlight_high_lbl)

        self.highlight_low_lbl = QLabel("Lowest Grade: —")
        self.highlight_low_lbl.setObjectName("MutedText")
        self.highlight_low_lbl.setWordWrap(True)
        summary_layout.addWidget(self.highlight_low_lbl)

        summary_layout.addSpacing(4)

        actions_label = QLabel("Quick Actions")
        actions_label.setObjectName("SectionTitle")
        summary_layout.addWidget(actions_label)

        self.quick_subject_btn = QPushButton("Add Subject")
        self.quick_subject_btn.setProperty("variant", "secondary")
        self.quick_subject_btn.setCursor(Qt.PointingHandCursor)
        self.quick_subject_btn.setIcon(get_icon("book-open", Colors.TEXT_PRIMARY, 16))
        self.quick_subject_btn.setIconSize(QSize(16, 16))
        self.quick_subject_btn.clicked.connect(self.add_subject_requested.emit)
        summary_layout.addWidget(self.quick_subject_btn)

        self.quick_grade_btn = QPushButton("Enter Grade")
        self.quick_grade_btn.setProperty("variant", "secondary")
        self.quick_grade_btn.setCursor(Qt.PointingHandCursor)
        self.quick_grade_btn.setIcon(get_icon("clipboard-list", Colors.TEXT_PRIMARY, 16))
        self.quick_grade_btn.setIconSize(QSize(16, 16))
        self.quick_grade_btn.clicked.connect(self.enter_grade_requested.emit)
        summary_layout.addWidget(self.quick_grade_btn)

        self.quick_reports_btn = QPushButton("View Reports & Rankings")
        self.quick_reports_btn.setProperty("variant", "secondary")
        self.quick_reports_btn.setCursor(Qt.PointingHandCursor)
        self.quick_reports_btn.setIcon(get_icon("bar-chart-3", Colors.TEXT_PRIMARY, 16))
        self.quick_reports_btn.setIconSize(QSize(16, 16))
        self.quick_reports_btn.clicked.connect(self.view_reports_requested.emit)
        summary_layout.addWidget(self.quick_reports_btn)

        columns.addWidget(summary_card, 1)
        body_layout.addLayout(columns, 1)

        root.addWidget(body, 1)

    def refresh(self):
        """Reload real statistics and recent records from the database."""
        try:
            with get_db_manager().session_scope() as session:
                student_svc = StudentService(session)
                subject_svc = SubjectService(session)
                grading_svc = GradingService(session)

                students = student_svc.get_all_students()
                subjects = subject_svc.get_all_subjects()
                summaries = grading_svc.get_student_summaries()
                analytics = grading_svc.get_grade_analytics()
                config = grading_svc.get_active_config()

            prec = config.rounding_precision if config else 2
            if analytics.total_grades > 0 and analytics.class_average is not None:
                self.highlight_avg_lbl.setText(
                    f"Class Average: {analytics.class_average:.{prec}f}"
                )
                if analytics.highest_grade:
                    hg = analytics.highest_grade
                    self.highlight_high_lbl.setText(
                        f"Highest: {hg.grade_value:.{prec}f} ({hg.student_name} • {hg.subject_code})"
                    )
                if analytics.lowest_grade:
                    lg = analytics.lowest_grade
                    self.highlight_low_lbl.setText(
                        f"Lowest: {lg.grade_value:.{prec}f} ({lg.student_name} • {lg.subject_code})"
                    )
            else:
                self.highlight_avg_lbl.setText("Class Average: —")
                self.highlight_high_lbl.setText("Highest Grade: —")
                self.highlight_low_lbl.setText("Lowest Grade: —")

            status_counts = Counter(s.status for s in students)
            passing = sum(1 for s in summaries if s.status == AcademicStatus.PASS)
            failing = sum(
                1
                for s in summaries
                if s.status in (AcademicStatus.FAIL, AcademicStatus.CONDITIONAL)
            )

            self.card_total_students.set_value(str(len(students)))
            self.card_subjects.set_value(str(len(subjects)))
            self.card_passing.set_value(str(passing))
            self.card_failing.set_value(str(failing))

            for key, lbl in self._status_rows.items():
                lbl.setText(str(status_counts.get(key, 0)))

            if not students:
                self.recent_stack.setCurrentWidget(self.recent_empty)
                return

            self.recent_stack.setCurrentWidget(self.recent_table)
            recent = sorted(students, key=lambda s: s.id, reverse=True)[:8]
            self.recent_table.setRowCount(0)
            for student in recent:
                row = self.recent_table.rowCount()
                self.recent_table.insertRow(row)
                self.recent_table.setItem(row, 0, QTableWidgetItem(student.student_id_num))
                self.recent_table.setItem(
                    row, 1, QTableWidgetItem(f"{student.last_name}, {student.first_name}")
                )
                self.recent_table.setItem(row, 2, QTableWidgetItem(student.course or "—"))
                year_txt = str(student.year_level) if student.year_level else "—"
                self.recent_table.setItem(row, 3, QTableWidgetItem(year_txt))

                status_item = QTableWidgetItem(student.status)
                status_color = STATUS_COLORS.get(student.status, Colors.TEXT_PRIMARY)
                status_item.setForeground(QColor(status_color))
                self.recent_table.setItem(row, 4, status_item)

        except DatabaseError as e:
            logger.error(f"Failed to refresh dashboard: {e}")
        except Exception as e:
            logger.error(f"Unexpected error refreshing dashboard: {e}")
