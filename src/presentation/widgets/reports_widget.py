"""Academic records, GWA rankings, grade highlights, and CSV report export widget."""

import csv
from datetime import datetime
from typing import List, Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLabel,
    QHeaderView,
    QFrame,
    QStackedWidget,
    QFileDialog,
    QMessageBox,
)

from src.application.grading_service import (
    GradeAnalytics,
    GradingService,
    StudentSummaryRow,
)
from src.common.constants import TABLE_ROW_HEIGHT
from src.common.exceptions import DatabaseError
from src.common.logger import logger
from src.domain.grading.grading_enums import AcademicStatus
from src.infrastructure.database.connection import get_db_manager
from src.infrastructure.database.models import GradingConfigurationModel
from src.presentation.components import EmptyState, PageHeader, StatCard
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


STATUS_COLORS = {
    AcademicStatus.PASS: Colors.SUCCESS,
    AcademicStatus.CONDITIONAL: Colors.WARNING,
    AcademicStatus.FAIL: Colors.DANGER,
    AcademicStatus.INCOMPLETE: Colors.TEXT_SECONDARY,
}


class ReportsWidget(QWidget):
    """Widget displaying class average, highest/lowest grades, rankings, and CSV export."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._summaries: List[StudentSummaryRow] = []
        self._analytics: Optional[GradeAnalytics] = None
        self._config: Optional[GradingConfigurationModel] = None
        self._create_ui()
        self.refresh()

    def _create_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = PageHeader(
            "Academic Records & Reports",
            "Class averages, highest & lowest grades, GWA calculations, and rankings",
        )
        self.export_button = QPushButton("Export CSV")
        self.export_button.setProperty("variant", "primary")
        self.export_button.setCursor(Qt.PointingHandCursor)
        self.export_button.setIcon(get_icon("download", Colors.SURFACE, 16))
        self.export_button.setIconSize(QSize(16, 16))
        self.export_button.clicked.connect(self._on_export_csv)
        self.header.add_action_widget(self.export_button)
        root.addWidget(self.header)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 24)
        body_layout.setSpacing(16)

        # Analytics summary cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)

        self.card_avg = StatCard(
            "Class Average", "—", "bar-chart-3", Colors.PRIMARY_NAVY, Colors.SECONDARY_BLUE_SOFT
        )
        self.card_highest = StatCard(
            "Highest Grade", "—", "graduation-cap", Colors.SUCCESS, Colors.SUCCESS_SOFT
        )
        self.card_lowest = StatCard(
            "Lowest Grade", "—", "info", Colors.DANGER, Colors.DANGER_SOFT
        )
        self.card_pass_fail = StatCard(
            "Passing / Failing", "0 / 0", "clipboard-list", Colors.SECONDARY_BLUE, Colors.SECONDARY_BLUE_SOFT
        )

        stats_row.addWidget(self.card_avg)
        stats_row.addWidget(self.card_highest)
        stats_row.addWidget(self.card_lowest)
        stats_row.addWidget(self.card_pass_fail)
        body_layout.addLayout(stats_row)

        card = QFrame()
        card.setObjectName("SurfaceCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(14)

        self.content_stack = QStackedWidget()

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Rank",
            "Student ID",
            "Student Name",
            "Course",
            "Subjects",
            "Total Credits",
            "GWA",
            "Remarks",
            "Academic Status",
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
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
        header.setSectionResizeMode(8, QHeaderView.ResizeToContents)

        self.empty_state = EmptyState(
            "bar-chart-3",
            "No Academic Records Yet",
            "Add students, configure subjects, and record grades to generate GWA rankings and reports.",
        )

        self.content_stack.addWidget(self.table)
        self.content_stack.addWidget(self.empty_state)
        card_layout.addWidget(self.content_stack, 1)

        footer = QHBoxLayout()
        self.info_label = QLabel("Total Students: 0")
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
        """Recalculate summaries and analytics from the database."""
        try:
            with get_db_manager().session_scope() as session:
                service = GradingService(session)
                self._config = service.get_active_config()
                self._summaries = service.get_student_summaries()
                self._analytics = service.get_grade_analytics()

            self._update_analytics_cards()

            if not self._summaries:
                self.content_stack.setCurrentWidget(self.empty_state)
                self.export_button.setEnabled(False)
                self.info_label.setText("Total Students: 0")
            else:
                self.content_stack.setCurrentWidget(self.table)
                self.export_button.setEnabled(True)
                self._populate_table()
                graded = sum(1 for s in self._summaries if s.gwa is not None)
                self.info_label.setText(
                    f"Students: {len(self._summaries)} ({graded} with recorded grades)"
                )

            if self._config:
                self.mode_label.setText(
                    f"Active System: {self._config.name} (Passing: {self._config.passing_grade})"
                )
        except DatabaseError as e:
            logger.error(f"Failed to load academic records: {e}")
            QMessageBox.critical(self, "Database Error", f"Failed to load reports:\n{e}")

    def _update_analytics_cards(self):
        a = self._analytics
        prec = self._config.rounding_precision if self._config else 2
        if not a or a.total_grades == 0:
            self.card_avg.set_value("—", "No grades recorded")
            self.card_highest.set_value("—", "")
            self.card_lowest.set_value("—", "")
            self.card_pass_fail.set_value("0 / 0", "Passing / Failing")
            return

        self.card_avg.set_value(
            f"{a.class_average:.{prec}f}",
            f"Across {a.total_grades} recorded grade(s)",
        )
        if a.highest_grade:
            self.card_highest.set_value(
                f"{a.highest_grade.grade_value:.{prec}f}",
                f"{a.highest_grade.student_name} • {a.highest_grade.subject_code}",
            )
        if a.lowest_grade:
            self.card_lowest.set_value(
                f"{a.lowest_grade.grade_value:.{prec}f}",
                f"{a.lowest_grade.student_name} • {a.lowest_grade.subject_code}",
            )
        self.card_pass_fail.set_value(
            f"{a.passing_students} / {a.failing_students}",
            "Passing / Failing students",
        )

    def _populate_table(self):
        self.table.setRowCount(0)
        prec = self._config.rounding_precision if self._config else 2
        for s in self._summaries:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(s.rank) if s.rank else "—"))
            self.table.setItem(row, 1, QTableWidgetItem(s.student_id_num))
            self.table.setItem(row, 2, QTableWidgetItem(s.student_name))
            self.table.setItem(row, 3, QTableWidgetItem(s.course))
            self.table.setItem(row, 4, QTableWidgetItem(str(s.subjects_count)))
            self.table.setItem(row, 5, QTableWidgetItem(f"{s.total_credits:.1f}"))
            self.table.setItem(
                row, 6, QTableWidgetItem(f"{s.gwa:.{prec}f}" if s.gwa is not None else "—")
            )
            self.table.setItem(row, 7, QTableWidgetItem(s.remarks))

            status_item = QTableWidgetItem(s.status.value)
            status_item.setForeground(
                QColor(STATUS_COLORS.get(s.status, Colors.TEXT_PRIMARY))
            )
            self.table.setItem(row, 8, status_item)

    def _on_export_csv(self):
        if not self._summaries:
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Academic Report",
            "academic_report.csv",
            "CSV Files (*.csv)",
        )
        if not file_path:
            return

        prec = self._config.rounding_precision if self._config else 2
        cfg_name = self._config.name if self._config else "Default"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        try:
            with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)

                # Report metadata header
                writer.writerow(["ACADEMIC GRADE REPORT"])
                writer.writerow(["Generated On", timestamp])
                writer.writerow(["Grading System", cfg_name])
                writer.writerow([])

                # Class analytics summary section
                writer.writerow(["CLASS SUMMARY"])
                writer.writerow(["Metric", "Value", "Student", "Subject"])
                writer.writerow(["Total Students", len(self._summaries), "", ""])
                if self._analytics and self._analytics.total_grades > 0:
                    a = self._analytics
                    writer.writerow(["Passing Students", a.passing_students, "", ""])
                    writer.writerow(["Failing / Conditional", a.failing_students, "", ""])
                    writer.writerow(["Class Average", f"{a.class_average:.{prec}f}", "", ""])
                    if a.highest_grade:
                        hg = a.highest_grade
                        writer.writerow([
                            "Highest Grade",
                            f"{hg.grade_value:.{prec}f}",
                            hg.student_name,
                            f"{hg.subject_code} - {hg.subject_name}",
                        ])
                    if a.lowest_grade:
                        lg = a.lowest_grade
                        writer.writerow([
                            "Lowest Grade",
                            f"{lg.grade_value:.{prec}f}",
                            lg.student_name,
                            f"{lg.subject_code} - {lg.subject_name}",
                        ])
                else:
                    writer.writerow(["Class Average", "N/A", "", ""])
                writer.writerow([])

                # Student rankings & GWA table
                writer.writerow(["STUDENT ACADEMIC RECORDS & RANKINGS"])
                writer.writerow([
                    "Rank",
                    "Student ID",
                    "Student Name",
                    "Course",
                    "Subjects Graded",
                    "Total Credits",
                    "GWA",
                    "Remarks",
                    "Academic Status",
                ])
                for s in self._summaries:
                    writer.writerow([
                        s.rank if s.rank else "-",
                        s.student_id_num,
                        s.student_name,
                        s.course,
                        s.subjects_count,
                        f"{s.total_credits:.1f}",
                        f"{s.gwa:.{prec}f}" if s.gwa is not None else "-",
                        s.remarks,
                        s.status.value,
                    ])

            QMessageBox.information(
                self, "Export Complete", f"Report exported to:\n{file_path}"
            )
        except OSError as e:
            QMessageBox.critical(self, "Export Failed", f"Could not write file:\n{e}")
