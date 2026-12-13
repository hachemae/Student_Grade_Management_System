"""Collapsible floating-card sidebar with hover-pill animation and click-to-expand."""

from typing import Dict, Tuple
from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QParallelAnimationGroup,
    QPropertyAnimation,
    QRect,
    QSize,
    QTimer,
    Qt,
    Signal,
)
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.common.constants import APP_VERSION
from src.presentation.icons import get_icon, get_logo_pixmap
from src.presentation.theme import Colors


COLLAPSED_WIDTH = 92
EXPANDED_WIDTH = 264


class Sidebar(QWidget):
    """Floating rounded-card sidebar: animates hover pill on items, expands on click."""

    page_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SidebarWrapper")
        self._expanded = False
        self._pinned = False
        self.setFixedWidth(COLLAPSED_WIDTH)
        self._nav_buttons: Dict[str, Tuple[QPushButton, str, str]] = {}
        self._active_key = ""
        self._hovered_key = ""
        self._anim_group: QParallelAnimationGroup | None = None
        self._pill_anim: QPropertyAnimation | None = None
        self._hover_anim: QPropertyAnimation | None = None

        self._leave_timer = QTimer(self)
        self._leave_timer.setSingleShot(True)
        self._leave_timer.setInterval(150)
        self._leave_timer.timeout.connect(self._on_leave_timeout)

        self._create_ui()
        self._apply_expanded_visibility(False)

    def _create_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(12, 12, 6, 12)
        outer.setSpacing(0)

        self.card = QFrame()
        self.card.setObjectName("Sidebar")
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header with SVG logo + title + circular white toggle button
        header = QWidget()
        header.setObjectName("SidebarHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(14, 16, 14, 16)
        header_layout.setSpacing(10)

        self.logo_label = QLabel()
        self.logo_label.setPixmap(get_logo_pixmap(32))
        self.logo_label.setFixedSize(32, 32)
        header_layout.addWidget(self.logo_label)

        self.title_col_widget = QWidget()
        title_col = QVBoxLayout(self.title_col_widget)
        title_col.setContentsMargins(0, 0, 0, 0)
        title_col.setSpacing(1)
        app_name = QLabel("Grade Manager")
        app_name.setObjectName("SidebarAppName")
        app_sub = QLabel("Academic System")
        app_sub.setObjectName("SidebarAppSubtitle")
        title_col.addWidget(app_name)
        title_col.addWidget(app_sub)
        header_layout.addWidget(self.title_col_widget, 1)

        self.toggle_btn = QPushButton()
        self.toggle_btn.setObjectName("SidebarToggleButton")
        self.toggle_btn.setFixedSize(28, 28)
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.setToolTip("Expand sidebar")
        self.toggle_btn.setIcon(get_icon("panel-left-open", Colors.PRIMARY_NAVY, 15))
        self.toggle_btn.setIconSize(QSize(15, 15))
        self.toggle_btn.clicked.connect(self.toggle_expanded)
        header_layout.addWidget(self.toggle_btn)

        layout.addWidget(header)

        # Navigation container (hosts sliding hover pill + active white pill behind buttons)
        self.nav_container = QWidget()
        nav_layout = QVBoxLayout(self.nav_container)
        nav_layout.setContentsMargins(12, 14, 12, 12)
        nav_layout.setSpacing(6)

        self.hover_pill = QFrame(self.nav_container)
        self.hover_pill.setObjectName("SidebarHoverPill")
        self.hover_pill.hide()

        self.active_pill = QFrame(self.nav_container)
        self.active_pill.setObjectName("SidebarActivePill")
        self.active_pill.hide()

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SidebarSearch")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.addAction(
            get_icon("search", Colors.TEXT_ON_NAVY_MUTED, 14),
            QLineEdit.LeadingPosition,
        )
        self.search_input.textChanged.connect(self._filter_nav)
        nav_layout.addWidget(self.search_input)
        nav_layout.addSpacing(4)

        self.section_label = QLabel("NAVIGATION")
        self.section_label.setObjectName("SidebarSectionLabel")
        self.section_label.setContentsMargins(6, 2, 0, 4)
        nav_layout.addWidget(self.section_label)

        self._add_nav_item(nav_layout, "dashboard", "Dashboard", "layout-dashboard")
        self._add_nav_item(nav_layout, "students", "Students", "users")
        self._add_nav_item(nav_layout, "subjects", "Subjects", "book-open")
        self._add_nav_item(nav_layout, "grades", "Grade Management", "clipboard-list")
        self._add_nav_item(nav_layout, "reports", "Reports & Records", "bar-chart-3")

        nav_layout.addStretch()

        divider_mid = QFrame()
        divider_mid.setFixedHeight(1)
        divider_mid.setStyleSheet(f"background-color: {Colors.SIDEBAR_BORDER};")
        nav_layout.addWidget(divider_mid)
        nav_layout.addSpacing(4)

        self._add_nav_item(nav_layout, "settings", "Settings", "settings")

        self.level_card = QPushButton("  College • 1.00–5.00")
        self.level_card.setObjectName("SidebarLevelCard")
        self.level_card.setCursor(Qt.PointingHandCursor)
        self.level_card.setToolTip("Click to change active education level")
        self.level_card.setIcon(get_icon("graduation-cap", "#93C5FD", 16))
        self.level_card.setIconSize(QSize(16, 16))
        self.level_card.clicked.connect(lambda: self._on_nav_clicked("settings"))
        nav_layout.addWidget(self.level_card)

        layout.addWidget(self.nav_container, 1)

        # Footer
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background-color: {Colors.SIDEBAR_BORDER};")
        layout.addWidget(divider)

        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 10, 16, 10)
        self.version_label = QLabel(f"v{APP_VERSION}")
        self.version_label.setObjectName("SidebarFooter")
        footer_layout.addWidget(self.version_label)
        footer_layout.addStretch()
        layout.addWidget(footer)

        outer.addWidget(self.card)

    def _add_nav_item(
        self, parent_layout: QVBoxLayout, key: str, label: str, icon_name: str
    ):
        btn = QPushButton("")
        btn.setObjectName("SidebarNavButton")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip(label)
        btn.setProperty("nav_key", key)
        btn.setIcon(get_icon(icon_name, Colors.TEXT_ON_NAVY_MUTED, 18))
        btn.setIconSize(QSize(18, 18))
        btn.setProperty("active", "false")
        btn.installEventFilter(self)
        btn.clicked.connect(lambda: self._on_nav_clicked(key))
        parent_layout.addWidget(btn)
        self._nav_buttons[key] = (btn, label, icon_name)

    def _on_nav_clicked(self, key: str):
        """Navigate to the clicked option and slide the sidebar open if collapsed."""
        self._leave_timer.stop()
        if not self._expanded:
            self._pinned = False
            self.set_expanded(True)
        self.page_requested.emit(key)

    def eventFilter(self, watched, event):
        """Animate the hover pill smoothly onto whichever nav item is hovered."""
        if isinstance(watched, QPushButton) and watched.objectName() == "SidebarNavButton":
            key = watched.property("nav_key")
            if event.type() == QEvent.Enter:
                self._hovered_key = key or ""
                self._animate_hover_pill(watched)
                if key != self._active_key:
                    _, _, icon_name = self._nav_buttons[key]
                    watched.setIcon(get_icon(icon_name, Colors.SURFACE, 18))
                    watched.setIconSize(QSize(20, 20))
            elif event.type() == QEvent.Leave:
                if key != self._active_key and key in self._nav_buttons:
                    _, _, icon_name = self._nav_buttons[key]
                    watched.setIcon(get_icon(icon_name, Colors.TEXT_ON_NAVY_MUTED, 18))
                    watched.setIconSize(QSize(18, 18))
                if self._hovered_key == key:
                    self._hovered_key = ""
                    QTimer.singleShot(40, self._hide_hover_if_unhovered)
        return super().eventFilter(watched, event)

    def _hide_hover_if_unhovered(self):
        if not self._hovered_key:
            self.hover_pill.hide()

    def _animate_hover_pill(self, btn: QPushButton):
        key = btn.property("nav_key")
        if key == self._active_key:
            self.hover_pill.hide()
            return

        target_rect: QRect = btn.geometry()
        if target_rect.width() <= 0 or target_rect.height() <= 0:
            return

        self.hover_pill.lower()
        self.active_pill.raise_()
        for b, _, _ in self._nav_buttons.values():
            b.raise_()

        if not self.hover_pill.isVisible():
            self.hover_pill.setGeometry(target_rect)
            self.hover_pill.show()
            return

        self._hover_anim = QPropertyAnimation(self.hover_pill, b"geometry")
        self._hover_anim.setDuration(150)
        self._hover_anim.setStartValue(self.hover_pill.geometry())
        self._hover_anim.setEndValue(target_rect)
        self._hover_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._hover_anim.start()

    def _filter_nav(self, text: str):
        query = text.strip().lower()
        for btn, label, _ in self._nav_buttons.values():
            btn.setVisible(not query or query in label.lower())
        QTimer.singleShot(0, lambda: self._sync_pill_geometry(animate=False))

    def set_level_badge(self, level_name: str):
        """Update the bottom level card text."""
        self.level_card.setText(f"  {level_name}")

    def is_expanded(self) -> bool:
        """Return whether the sidebar is currently expanded."""
        return self._expanded

    def enterEvent(self, event):
        """Cancel pending auto-shrink if cursor re-enters the sidebar."""
        self._leave_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Auto-shrink back to collapsed width when cursor leaves the expanded sidebar."""
        if self._expanded and not self._pinned and not self.search_input.hasFocus():
            self._leave_timer.start()
        super().leaveEvent(event)

    def _on_leave_timeout(self):
        if (
            self._expanded
            and not self._pinned
            and not self.underMouse()
            and not self.search_input.hasFocus()
        ):
            self.set_expanded(False)

    def toggle_expanded(self):
        """Slide between expanded and collapsed states (and pin/unpin if toggled)."""
        self._pinned = not self._expanded
        self._leave_timer.stop()
        self.set_expanded(not self._expanded)

    def _apply_expanded_visibility(self, expanded: bool):
        self.logo_label.setVisible(expanded)
        self.title_col_widget.setVisible(expanded)
        self.search_input.setVisible(expanded)
        self.section_label.setVisible(expanded)
        self.level_card.setVisible(expanded)
        self.version_label.setText(f"SGMS v{APP_VERSION}" if expanded else f"v{APP_VERSION}")

        if expanded:
            self.toggle_btn.setIcon(get_icon("panel-left-close", Colors.PRIMARY_NAVY, 15))
            self.toggle_btn.setToolTip("Collapse sidebar")
        else:
            self.search_input.clear()
            self.toggle_btn.setIcon(get_icon("panel-left-open", Colors.PRIMARY_NAVY, 15))
            self.toggle_btn.setToolTip("Expand sidebar")

        for btn, label, _ in self._nav_buttons.values():
            btn.setText(f"  {label}" if expanded else "")

    def set_expanded(self, expanded: bool):
        """Slide sidebar smoothly open or closed."""
        if self._expanded == expanded:
            return
        self._expanded = expanded
        self.hover_pill.hide()

        start_w = self.width()
        end_w = EXPANDED_WIDTH if expanded else COLLAPSED_WIDTH

        self._apply_expanded_visibility(expanded)

        anim_min = QPropertyAnimation(self, b"minimumWidth")
        anim_min.setDuration(220)
        anim_min.setStartValue(start_w)
        anim_min.setEndValue(end_w)
        anim_min.setEasingCurve(QEasingCurve.OutCubic)

        anim_max = QPropertyAnimation(self, b"maximumWidth")
        anim_max.setDuration(220)
        anim_max.setStartValue(start_w)
        anim_max.setEndValue(end_w)
        anim_max.setEasingCurve(QEasingCurve.OutCubic)

        self._anim_group = QParallelAnimationGroup(self)
        self._anim_group.addAnimation(anim_min)
        self._anim_group.addAnimation(anim_max)
        self._anim_group.finished.connect(lambda: self._sync_pill_geometry(animate=False))
        self._anim_group.start()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_pill_geometry(animate=False)

    def _sync_pill_geometry(self, animate: bool = True):
        """Move or resize the white active pill to match the active button."""
        if not self._active_key or self._active_key not in self._nav_buttons:
            return
        btn, _, _ = self._nav_buttons[self._active_key]
        if not btn.isVisible():
            self.active_pill.hide()
            return

        target_rect: QRect = btn.geometry()
        if target_rect.width() <= 0 or target_rect.height() <= 0:
            return

        self.hover_pill.lower()
        self.active_pill.lower()
        for b, _, _ in self._nav_buttons.values():
            b.raise_()

        if not self.active_pill.isVisible() or not animate:
            self.active_pill.setGeometry(target_rect)
            self.active_pill.show()
            return

        self._pill_anim = QPropertyAnimation(self.active_pill, b"geometry")
        self._pill_anim.setDuration(180)
        self._pill_anim.setStartValue(self.active_pill.geometry())
        self._pill_anim.setEndValue(target_rect)
        self._pill_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._pill_anim.start()

    def set_active(self, key: str):
        """Highlight the active navigation item with the sliding white pill."""
        self._active_key = key
        self.hover_pill.hide()
        for item_key, (btn, _, icon_name) in self._nav_buttons.items():
            is_active = item_key == key
            btn.setProperty("active", "true" if is_active else "false")
            icon_color = Colors.PRIMARY_NAVY if is_active else Colors.TEXT_ON_NAVY_MUTED
            btn.setIcon(get_icon(icon_name, icon_color, 18))
            btn.setIconSize(QSize(18, 18))
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        QTimer.singleShot(0, lambda: self._sync_pill_geometry(animate=True))
