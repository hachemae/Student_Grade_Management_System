"""Main application window with sidebar navigation."""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
    QStatusBar,
    QMessageBox,
)
from PySide6.QtGui import QAction

from src.application.grading_service import GradingService
from src.common.constants import APP_NAME, APP_VERSION, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from src.common.logger import logger
from src.infrastructure.database.connection import get_db_manager
from src.presentation.components import Sidebar
from src.presentation.icons import get_logo_icon
from src.presentation.widgets.dashboard_widget import DashboardWidget
from src.presentation.widgets.students_widget import StudentsWidget
from src.presentation.widgets.subjects_widget import SubjectsWidget
from src.presentation.widgets.grades_widget import GradesWidget
from src.presentation.widgets.reports_widget import ReportsWidget
from src.presentation.widgets.settings_widget import SettingsWidget


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setWindowIcon(get_logo_icon())
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(1220, 820)

        self._create_actions()
        self._create_menu_bar()
        self._create_central_widget()
        self._create_status_bar()
        self._sync_level_badge()
        self._navigate_to("dashboard")

        logger.info("Main window initialized")

    def _create_actions(self):
        """Create menu actions."""
        self.exit_action = QAction("E&xit", self)
        self.exit_action.setShortcut("Ctrl+Q")
        self.exit_action.setStatusTip("Exit application")
        self.exit_action.triggered.connect(self.close)

        self.dashboard_action = QAction("&Dashboard", self)
        self.dashboard_action.setShortcut("Ctrl+1")
        self.dashboard_action.triggered.connect(lambda: self._navigate_to("dashboard"))

        self.add_student_action = QAction("&Add Student...", self)
        self.add_student_action.setShortcut("Ctrl+N")
        self.add_student_action.triggered.connect(self._open_add_student)

        self.view_students_action = QAction("&View Students", self)
        self.view_students_action.setShortcut("Ctrl+2")
        self.view_students_action.triggered.connect(lambda: self._navigate_to("students"))

        self.view_subjects_action = QAction("Manage S&ubjects", self)
        self.view_subjects_action.setShortcut("Ctrl+3")
        self.view_subjects_action.triggered.connect(lambda: self._navigate_to("subjects"))

        self.view_grades_action = QAction("Manage &Grades", self)
        self.view_grades_action.setShortcut("Ctrl+4")
        self.view_grades_action.triggered.connect(lambda: self._navigate_to("grades"))

        self.view_reports_action = QAction("View &Reports", self)
        self.view_reports_action.setShortcut("Ctrl+5")
        self.view_reports_action.triggered.connect(lambda: self._navigate_to("reports"))

        self.settings_action = QAction("Grading &Settings", self)
        self.settings_action.setShortcut("Ctrl+,")
        self.settings_action.triggered.connect(lambda: self._navigate_to("settings"))

        self.about_action = QAction("&About", self)
        self.about_action.triggered.connect(self._show_about_dialog)

    def _create_menu_bar(self):
        """Create menu bar with all functional modules."""
        menubar = self.menuBar()

        file_menu = menubar.addMenu("&File")
        file_menu.addAction(self.dashboard_action)
        file_menu.addAction(self.settings_action)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)

        students_menu = menubar.addMenu("&Students")
        students_menu.addAction(self.add_student_action)
        students_menu.addAction(self.view_students_action)

        academics_menu = menubar.addMenu("&Academics")
        academics_menu.addAction(self.view_subjects_action)
        academics_menu.addAction(self.view_grades_action)
        academics_menu.addAction(self.view_reports_action)

        help_menu = menubar.addMenu("&Help")
        help_menu.addAction(self.about_action)

    def _create_central_widget(self):
        """Create sidebar + stacked page layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_requested.connect(self._navigate_to)
        layout.addWidget(self.sidebar)

        self.page_stack = QStackedWidget()
        layout.addWidget(self.page_stack, 1)

        self.dashboard_widget = DashboardWidget()
        self.students_widget = StudentsWidget()
        self.subjects_widget = SubjectsWidget()
        self.grades_widget = GradesWidget()
        self.reports_widget = ReportsWidget()
        self.settings_widget = SettingsWidget()

        # Quick actions from Dashboard
        self.dashboard_widget.add_student_requested.connect(self._open_add_student)
        self.dashboard_widget.add_subject_requested.connect(self._open_add_subject)
        self.dashboard_widget.enter_grade_requested.connect(self._open_enter_grade)
        self.dashboard_widget.view_students_requested.connect(
            lambda: self._navigate_to("students")
        )
        self.dashboard_widget.view_reports_requested.connect(
            lambda: self._navigate_to("reports")
        )

        # Cross-page synchronization
        self.students_widget.students_changed.connect(self._refresh_all_views)
        self.subjects_widget.subjects_changed.connect(self._refresh_all_views)
        self.grades_widget.grades_changed.connect(self._refresh_all_views)
        self.settings_widget.settings_changed.connect(self._refresh_all_views)

        self._pages = {
            "dashboard": self.dashboard_widget,
            "students": self.students_widget,
            "subjects": self.subjects_widget,
            "grades": self.grades_widget,
            "reports": self.reports_widget,
            "settings": self.settings_widget,
        }

        for page in self._pages.values():
            self.page_stack.addWidget(page)

    def _sync_level_badge(self):
        """Update the sidebar's active education level badge."""
        try:
            with get_db_manager().session_scope() as session:
                cfg = GradingService(session).get_active_config()
            self.sidebar.set_level_badge(cfg.name)
        except Exception as e:
            logger.error(f"Failed to sync sidebar level badge: {e}")

    def _refresh_all_views(self):
        """Keep dashboard, grades, reports, and sidebar badge in sync after any data change."""
        self._sync_level_badge()
        self.dashboard_widget.refresh()
        self.grades_widget.refresh()
        self.reports_widget.refresh()

    def _navigate_to(self, key: str):
        """Switch active page and update sidebar state."""
        widget = self._pages.get(key)
        if not widget:
            return
        self.page_stack.setCurrentWidget(widget)
        self.sidebar.set_active(key)
        if hasattr(widget, "refresh"):
            widget.refresh()

    def _create_status_bar(self):
        """Create status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _show_about_dialog(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            f"About {APP_NAME}",
            f"<h3>{APP_NAME}</h3>"
            f"<p>Version {APP_VERSION}</p>"
            f"<p>A desktop application for managing student records, "
            f"subjects, grades, GWA calculations, and academic reports.</p>"
            f"<p><b>Supported Grading Systems:</b></p>"
            f"<ul>"
            f"<li>Percentage-Based Grading (0–100)</li>"
            f"<li>College Numerical Grading (1.00–5.00)</li>"
            f"</ul>",
        )

    def _open_add_student(self):
        """Navigate to Students page and open the Add Student dialog."""
        self._navigate_to("students")
        self.students_widget.student_table.add_button.click()

    def _open_add_subject(self):
        """Navigate to Subjects page and open the Add Subject dialog."""
        self._navigate_to("subjects")
        self.subjects_widget.add_button.click()

    def _open_enter_grade(self):
        """Navigate to Grade Management page and open the Enter Grade dialog."""
        self._navigate_to("grades")
        self.grades_widget.add_button.click()

    def closeEvent(self, event):
        """Handle window close event."""
        reply = QMessageBox.question(
            self,
            "Confirm Exit",
            "Are you sure you want to exit?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            logger.info("Application closing")
            event.accept()
        else:
            event.ignore()
