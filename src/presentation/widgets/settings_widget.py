"""Education level & grading system settings widget with auto-switching."""

from decimal import Decimal
from typing import List
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QComboBox,
    QDoubleSpinBox,
    QPushButton,
    QLabel,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)

from src.application.grading_service import GradingService
from src.common.exceptions import DatabaseError, ValidationError
from src.common.logger import logger
from src.domain.grading.grading_enums import GradingMode
from src.infrastructure.database.connection import get_db_manager
from src.infrastructure.database.models import GradingConfigurationModel
from src.presentation.components import PageHeader
from src.presentation.icons import get_icon
from src.presentation.theme import Colors


COLLEGE_SCALE_ROWS = [
    ("1.00", "97% – 100%", "Excellent"),
    ("1.25", "94% – 96%", "Very Good / Superior"),
    ("1.50", "91% – 93%", "Very Good"),
    ("1.75", "88% – 90%", "Good"),
    ("2.00", "85% – 87%", "Good / Very Satisfactory"),
    ("2.25", "82% – 84%", "Satisfactory"),
    ("2.50", "79% – 81%", "Satisfactory / Fair"),
    ("2.75", "76% – 78%", "Fair"),
    ("3.00", "75%", "Passed (Lowest passing grade)"),
    ("4.00", "70% – 74%", "Conditional (Requires removal exam)"),
    ("5.00", "Below 70% / 75%", "Failed (Flat 5)"),
]


class SettingsWidget(QWidget):
    """Widget for selecting education level (College / High School / Elementary)."""

    settings_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._configs: List[GradingConfigurationModel] = []
        self._create_ui()
        self.refresh()

    def _create_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = PageHeader(
            "Settings",
            "Select your education level to automatically switch the active grading system",
        )
        root.addWidget(self.header)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 24)
        body_layout.setSpacing(20)

        # Left card: Level & threshold configuration
        card = QFrame()
        card.setObjectName("SurfaceCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 20, 24, 20)
        card_layout.setSpacing(16)

        section_title = QLabel("Education Level & Grading System")
        section_title.setObjectName("SectionTitle")
        card_layout.addWidget(section_title)

        auto_note = QLabel(
            "Changing the education level automatically updates grade entry bounds, "
            "pass/fail rules, GWA calculations, and reports."
        )
        auto_note.setObjectName("MutedText")
        auto_note.setWordWrap(True)
        card_layout.addWidget(auto_note)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.mode_combo = QComboBox()
        self.mode_combo.currentIndexChanged.connect(self._on_level_changed)
        form.addRow("Education Level:", self.mode_combo)

        self.range_label = QLabel()
        self.range_label.setObjectName("MutedText")
        form.addRow("Scale Range:", self.range_label)

        self.passing_spin = QDoubleSpinBox()
        self.passing_spin.setDecimals(2)
        form.addRow("Passing Grade Threshold:", self.passing_spin)

        self.conditional_spin = QDoubleSpinBox()
        self.conditional_spin.setDecimals(2)
        self.conditional_label = QLabel("Conditional Grade Threshold:")
        form.addRow(self.conditional_label, self.conditional_spin)

        card_layout.addLayout(form)

        self.rule_note = QLabel()
        self.rule_note.setObjectName("MutedText")
        self.rule_note.setWordWrap(True)
        card_layout.addWidget(self.rule_note)

        card_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.save_btn = QPushButton("Save Thresholds")
        self.save_btn.setProperty("variant", "primary")
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setIcon(get_icon("check", Colors.SURFACE, 16))
        self.save_btn.setIconSize(QSize(16, 16))
        self.save_btn.clicked.connect(self._on_save_thresholds)
        btn_row.addWidget(self.save_btn)
        card_layout.addLayout(btn_row)

        body_layout.addWidget(card, 1)

        # Right card: Active Grading Scale Reference
        self.ref_card = QFrame()
        self.ref_card.setObjectName("SurfaceCard")
        ref_layout = QVBoxLayout(self.ref_card)
        ref_layout.setContentsMargins(24, 20, 24, 20)
        ref_layout.setSpacing(12)

        self.ref_title = QLabel("College Numerical Grade Equivalents")
        self.ref_title.setObjectName("SectionTitle")
        ref_layout.addWidget(self.ref_title)

        self.ref_subtitle = QLabel("1.00 is highest, 3.00 is lowest passing, 5.00 is Failed")
        self.ref_subtitle.setObjectName("MutedText")
        ref_layout.addWidget(self.ref_subtitle)

        self.scale_table = QTableWidget()
        self.scale_table.setColumnCount(3)
        self.scale_table.setHorizontalHeaderLabels(["Grade", "Percentage Equivalent", "Description"])
        self.scale_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.scale_table.setSelectionMode(QTableWidget.NoSelection)
        self.scale_table.setAlternatingRowColors(True)
        self.scale_table.verticalHeader().setVisible(False)
        self.scale_table.verticalHeader().setDefaultSectionSize(28)

        hdr = self.scale_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.Stretch)
        ref_layout.addWidget(self.scale_table, 1)

        body_layout.addWidget(self.ref_card, 1)
        root.addWidget(body, 1)

    def refresh(self):
        """Load grading configurations from database."""
        try:
            with get_db_manager().session_scope() as session:
                service = GradingService(session)
                self._configs = service.get_all_configs()

            self.mode_combo.blockSignals(True)
            self.mode_combo.clear()
            active_idx = 0
            for idx, cfg in enumerate(self._configs):
                self.mode_combo.addItem(cfg.name, cfg.id)
                if cfg.is_active:
                    active_idx = idx
            self.mode_combo.setCurrentIndex(active_idx)
            self.mode_combo.blockSignals(False)
            self._sync_ui_for_config(self._selected_config())
        except DatabaseError as e:
            logger.error(f"Failed to load settings: {e}")

    def _selected_config(self) -> GradingConfigurationModel | None:
        cfg_id = self.mode_combo.currentData()
        return next((c for c in self._configs if c.id == cfg_id), None)

    def _on_level_changed(self):
        """Auto-switch active grading configuration when education level changes."""
        cfg = self._selected_config()
        if not cfg:
            return
        try:
            with get_db_manager().session_scope() as session:
                service = GradingService(session)
                updated = service.set_active_config(cfg.id)
                self._configs = service.get_all_configs()
            self._sync_ui_for_config(updated)
            self.settings_changed.emit()
        except DatabaseError as e:
            QMessageBox.critical(self, "Database Error", str(e))

    def _sync_ui_for_config(self, cfg: GradingConfigurationModel | None):
        if not cfg:
            return

        self.range_label.setText(f"{cfg.min_grade} to {cfg.max_grade}")
        self.passing_spin.setRange(float(cfg.min_grade), float(cfg.max_grade))
        self.passing_spin.setSingleStep(float(cfg.grade_increment))
        self.passing_spin.setValue(float(cfg.passing_grade))

        is_college = cfg.grading_mode == GradingMode.COLLEGE_NUMERICAL.value
        self.conditional_label.setVisible(is_college)
        self.conditional_spin.setVisible(is_college)

        self.scale_table.setRowCount(0)
        if is_college:
            self.conditional_spin.setRange(float(cfg.min_grade), float(cfg.max_grade))
            self.conditional_spin.setSingleStep(float(cfg.grade_increment))
            self.conditional_spin.setValue(float(cfg.conditional_grade or Decimal("4.00")))
            self.rule_note.setText(
                "College (1.00–5.00): 1.00 is the highest grade, 3.00 is the lowest passing grade, "
                "4.00 is Conditional, and 5.00 (Flat 5) is Failed."
            )
            self.ref_title.setText("College Numerical Grade Equivalents")
            self.ref_subtitle.setText("1.00 is highest, 3.00 is lowest passing, 5.00 is Failed")
            for grade_str, pct_str, desc_str in COLLEGE_SCALE_ROWS:
                r = self.scale_table.rowCount()
                self.scale_table.insertRow(r)
                self.scale_table.setItem(r, 0, QTableWidgetItem(grade_str))
                self.scale_table.setItem(r, 1, QTableWidgetItem(pct_str))
                self.scale_table.setItem(r, 2, QTableWidgetItem(desc_str))
        else:
            self.rule_note.setText(
                f"{cfg.name}: Grades at or above {cfg.passing_grade} pass; "
                f"grades below {cfg.passing_grade} are marked Failed."
            )
            self.ref_title.setText(f"{cfg.name} Scale")
            self.ref_subtitle.setText(f"0.00 to 100.00 (Passing threshold: {cfg.passing_grade})")
            for grade_str, pct_str, desc_str in [
                ("90 – 100", "90% – 100%", "Outstanding"),
                ("85 – 89", "85% – 89%", "Very Satisfactory"),
                ("80 – 84", "80% – 84%", "Satisfactory"),
                ("75 – 79", "75% – 79%", "Passed"),
                ("Below 75", "< 75%", "Failed"),
            ]:
                r = self.scale_table.rowCount()
                self.scale_table.insertRow(r)
                self.scale_table.setItem(r, 0, QTableWidgetItem(grade_str))
                self.scale_table.setItem(r, 1, QTableWidgetItem(pct_str))
                self.scale_table.setItem(r, 2, QTableWidgetItem(desc_str))

    def _on_save_thresholds(self):
        cfg = self._selected_config()
        if not cfg:
            return

        passing = Decimal(f"{self.passing_spin.value():.2f}")
        conditional = (
            Decimal(f"{self.conditional_spin.value():.2f}")
            if cfg.grading_mode == GradingMode.COLLEGE_NUMERICAL.value
            else None
        )

        try:
            with get_db_manager().session_scope() as session:
                service = GradingService(session)
                service.set_active_config(cfg.id)
                service.update_passing_grade(cfg.id, passing, conditional)

            self.refresh()
            self.settings_changed.emit()
            QMessageBox.information(
                self,
                "Thresholds Saved",
                f"Updated thresholds for {cfg.name}.",
            )
        except (ValidationError, DatabaseError) as e:
            QMessageBox.warning(self, "Error", str(e))
