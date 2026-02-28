"""
Reusable UI widgets for SKE Monitor.
"""

from PyQt6.QtWidgets import (
    QWidget, QLabel, QFrame, QVBoxLayout, QHBoxLayout,
    QPushButton, QProgressBar, QSizePolicy
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QFont, QColor

from .styles import get_status_color


class MetricCard(QFrame):
    """A metric display card with icon, value, and label."""

    def __init__(self, title: str, value: str = "--", icon: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumWidth(160)
        self.setMinimumHeight(100)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        top_row = QHBoxLayout()
        if icon:
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI Emoji", 18))
            icon_label.setStyleSheet("color: #2d6ae0; background: transparent;")
            top_row.addWidget(icon_label)
        top_row.addStretch()
        layout.addLayout(top_row)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("metric_value")
        self.value_label.setStyleSheet(
            "font-size: 22px; font-weight: 700; color: #2d6ae0; background: transparent;"
        )
        layout.addWidget(self.value_label)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("metric_label")
        self.title_label.setStyleSheet(
            "font-size: 11px; color: #9ea3b0; background: transparent; font-weight: 500;"
        )
        layout.addWidget(self.title_label)

    def update_value(self, value: str, color: str = "#2d6ae0"):
        self.value_label.setText(value)
        self.value_label.setStyleSheet(
            f"font-size: 22px; font-weight: 700; color: {color}; background: transparent;"
        )


class StatusBadge(QLabel):
    """A colored status badge label."""

    def __init__(self, status: str, parent=None):
        super().__init__(parent)
        self.set_status(status)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def set_status(self, status: str):
        color = get_status_color(status)
        self.setText(status)
        self.setStyleSheet(
            f"""
            QLabel {{
                color: {color};
                background-color: {color}22;
                border: 1px solid {color}66;
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: 600;
            }}
            """
        )


class ResourceBar(QWidget):
    """CPU/Memory usage bar with label."""

    def __init__(self, label: str, value: float = 0, max_val: float = 100, unit: str = "%", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        lbl = QLabel(label)
        lbl.setFixedWidth(80)
        lbl.setStyleSheet("color: #9ea3b0; font-size: 12px; background: transparent;")
        layout.addWidget(lbl)

        self.bar = QProgressBar()
        self.bar.setMaximum(int(max_val) if max_val > 0 else 100)
        self.bar.setValue(int(min(value, max_val)))
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        layout.addWidget(self.bar)

        pct = (value / max_val * 100) if max_val > 0 else 0
        if pct > 90:
            self.bar.setProperty("critical", True)
        elif pct > 70:
            self.bar.setProperty("warning", True)

        self.val_label = QLabel(f"{value:.0f}{unit}")
        self.val_label.setFixedWidth(80)
        self.val_label.setStyleSheet("color: #e0e0e0; font-size: 12px; text-align: right; background: transparent;")
        self.val_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.val_label)


class SectionHeader(QLabel):
    """A styled section header."""

    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("section_header")
        self.setStyleSheet(
            """
            QLabel {
                font-size: 11px;
                font-weight: 600;
                color: #6b8cda;
                text-transform: uppercase;
                letter-spacing: 1px;
                background: transparent;
                padding: 4px 0;
            }
            """
        )


class Separator(QFrame):
    """A horizontal separator line."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setFrameShadow(QFrame.Shadow.Sunken)
        self.setStyleSheet("background-color: #2d3139; max-height: 1px; border: none;")
        self.setFixedHeight(1)


class CopyablePasswordField(QWidget):
    """Password field that hides value but allows copy to clipboard."""

    def __init__(self, password: str = "", parent=None):
        super().__init__(parent)
        self._password = password

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.display = QLabel("••••••••••••••••")
        self.display.setStyleSheet(
            """
            QLabel {
                background-color: #252830;
                color: #9ea3b0;
                border: 1px solid #3d4250;
                border-radius: 4px;
                padding: 6px 10px;
                font-family: monospace;
                font-size: 13px;
                letter-spacing: 2px;
            }
            """
        )
        layout.addWidget(self.display, 1)

        self.copy_btn = QPushButton("Copy")
        self.copy_btn.setObjectName("secondary")
        self.copy_btn.setFixedWidth(60)
        self.copy_btn.setFixedHeight(30)
        self.copy_btn.setToolTip("Copy password to clipboard")
        self.copy_btn.clicked.connect(self._copy_to_clipboard)
        layout.addWidget(self.copy_btn)

    def set_password(self, password: str):
        self._password = password
        self.display.setText("••••••••••••••••" if password else "(not loaded)")

    def _copy_to_clipboard(self):
        if self._password:
            try:
                import pyperclip
                pyperclip.copy(self._password)
            except Exception:
                from PyQt6.QtWidgets import QApplication
                QApplication.clipboard().setText(self._password)
            self.copy_btn.setText("Copied!")
            self.copy_btn.setStyleSheet(
                "background-color: #27ae60; color: white; border: none; border-radius: 4px; font-weight: 600;"
            )
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(2000, self._reset_copy_btn)

    def _reset_copy_btn(self):
        self.copy_btn.setText("Copy")
        self.copy_btn.setObjectName("secondary")
        self.copy_btn.setStyleSheet("")


class LoadingSpinner(QLabel):
    """Simple animated loading spinner."""

    FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._frame = 0
        self._timer = None
        self.setText("⠋")
        self.setStyleSheet("color: #2d6ae0; font-size: 18px; background: transparent;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def start(self):
        from PyQt6.QtCore import QTimer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(80)
        self.show()

    def stop(self):
        if self._timer:
            self._timer.stop()
        self.hide()

    def _tick(self):
        self._frame = (self._frame + 1) % len(self.FRAMES)
        self.setText(self.FRAMES[self._frame])


class ConnectedBadge(QWidget):
    """Shows connection status with colored dot."""

    def __init__(self, connected: bool = False, text: str = "", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.dot = QLabel("●")
        layout.addWidget(self.dot)

        if text:
            self.text_label = QLabel(text)
            self.text_label.setStyleSheet("background: transparent;")
            layout.addWidget(self.text_label)

        self.set_connected(connected)

    def set_connected(self, connected: bool, error: str = ""):
        if error:
            color = "#e74c3c"
            tooltip = f"Error: {error}"
        elif connected:
            color = "#27ae60"
            tooltip = "Connected"
        else:
            color = "#9ea3b0"
            tooltip = "Disconnected"
        self.dot.setStyleSheet(f"color: {color}; font-size: 14px; background: transparent;")
        self.setToolTip(tooltip)
