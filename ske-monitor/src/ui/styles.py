"""
Dark theme stylesheet for SKE Monitor.
High-contrast, professional dark UI.
"""

DARK_STYLESHEET = """
/* ==================== GLOBAL ==================== */
QWidget {
    background-color: #1a1d23;
    color: #e0e0e0;
    font-family: 'Segoe UI', 'Inter', 'SF Pro Display', Arial, sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #1a1d23;
}

/* ==================== TABS ==================== */
QTabWidget::pane {
    border: 1px solid #2d3139;
    background-color: #1e2128;
    border-radius: 6px;
}

QTabBar::tab {
    background-color: #252830;
    color: #9ea3b0;
    padding: 10px 24px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-size: 13px;
    font-weight: 500;
    min-width: 140px;
}

QTabBar::tab:selected {
    background-color: #2d6ae0;
    color: #ffffff;
    font-weight: 600;
}

QTabBar::tab:hover:!selected {
    background-color: #2d3139;
    color: #c0c4d0;
}

/* ==================== TABLES ==================== */
QTableWidget {
    background-color: #1e2128;
    alternate-background-color: #22252d;
    gridline-color: #2d3139;
    selection-background-color: #2d4a8e;
    selection-color: #ffffff;
    border: 1px solid #2d3139;
    border-radius: 4px;
}

QTableWidget::item {
    padding: 6px 8px;
    border: none;
}

QTableWidget::item:selected {
    background-color: #2d4a8e;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #252830;
    color: #9ea3b0;
    padding: 8px 10px;
    border: none;
    border-right: 1px solid #2d3139;
    border-bottom: 2px solid #2d6ae0;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QHeaderView::section:hover {
    background-color: #2d3139;
    color: #e0e0e0;
}

/* ==================== TREE WIDGET ==================== */
QTreeWidget {
    background-color: #1e2128;
    alternate-background-color: #22252d;
    border: 1px solid #2d3139;
    border-radius: 4px;
    gridline-color: #2d3139;
    selection-background-color: #2d4a8e;
}

QTreeWidget::item {
    padding: 5px 4px;
    border: none;
}

QTreeWidget::item:selected {
    background-color: #2d4a8e;
    color: #ffffff;
}

QTreeWidget::item:hover {
    background-color: #252f44;
}

QTreeWidget::branch {
    background-color: #1e2128;
}

/* ==================== BUTTONS ==================== */
QPushButton {
    background-color: #2d6ae0;
    color: #ffffff;
    border: none;
    padding: 8px 18px;
    border-radius: 5px;
    font-weight: 600;
    font-size: 13px;
    min-height: 32px;
}

QPushButton:hover {
    background-color: #3a7aef;
}

QPushButton:pressed {
    background-color: #2558c5;
}

QPushButton:disabled {
    background-color: #2d3139;
    color: #5a5f6e;
}

QPushButton#danger {
    background-color: #c0392b;
}

QPushButton#danger:hover {
    background-color: #e74c3c;
}

QPushButton#success {
    background-color: #27ae60;
}

QPushButton#success:hover {
    background-color: #2ecc71;
}

QPushButton#secondary {
    background-color: #2d3139;
    color: #c0c4d0;
}

QPushButton#secondary:hover {
    background-color: #363b45;
    color: #e0e0e0;
}

QPushButton#icon_btn {
    background-color: transparent;
    padding: 4px 8px;
    min-height: 28px;
    font-size: 16px;
}

QPushButton#icon_btn:hover {
    background-color: #2d3139;
}

/* ==================== INPUTS ==================== */
QLineEdit {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #3d4250;
    border-radius: 5px;
    padding: 7px 10px;
    font-size: 13px;
    selection-background-color: #2d6ae0;
}

QLineEdit:focus {
    border: 1px solid #2d6ae0;
    background-color: #1e2128;
}

QLineEdit:read-only {
    background-color: #1a1d23;
    color: #9ea3b0;
}

QTextEdit, QPlainTextEdit {
    background-color: #13151a;
    color: #c9d1d9;
    border: 1px solid #2d3139;
    border-radius: 4px;
    padding: 8px;
    font-family: 'Consolas', 'JetBrains Mono', 'Courier New', monospace;
    font-size: 12px;
    selection-background-color: #2d4a8e;
}

/* ==================== COMBO BOX ==================== */
QComboBox {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #3d4250;
    border-radius: 5px;
    padding: 6px 10px;
    font-size: 13px;
    min-width: 140px;
}

QComboBox:hover {
    border: 1px solid #2d6ae0;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #9ea3b0;
    margin-right: 6px;
}

QComboBox QAbstractItemView {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #2d6ae0;
    selection-background-color: #2d4a8e;
    border-radius: 4px;
    padding: 4px;
}

/* ==================== SCROLL BAR ==================== */
QScrollBar:vertical {
    background-color: #1a1d23;
    width: 8px;
    margin: 0;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background-color: #3d4250;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4d5260;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #1a1d23;
    height: 8px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal {
    background-color: #3d4250;
    border-radius: 4px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #4d5260;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ==================== LABELS ==================== */
QLabel {
    background-color: transparent;
}

QLabel#title {
    font-size: 20px;
    font-weight: 700;
    color: #e0e0e0;
}

QLabel#subtitle {
    font-size: 14px;
    color: #9ea3b0;
}

QLabel#section_header {
    font-size: 12px;
    font-weight: 600;
    color: #6b8cda;
    text-transform: uppercase;
    letter-spacing: 1px;
}

QLabel#status_ok {
    color: #27ae60;
    font-weight: 600;
}

QLabel#status_error {
    color: #e74c3c;
    font-weight: 600;
}

QLabel#status_warning {
    color: #f39c12;
    font-weight: 600;
}

QLabel#metric_value {
    font-size: 24px;
    font-weight: 700;
    color: #2d6ae0;
}

QLabel#metric_label {
    font-size: 11px;
    color: #9ea3b0;
    font-weight: 500;
}

/* ==================== SPLITTER ==================== */
QSplitter::handle {
    background-color: #2d3139;
}

QSplitter::handle:horizontal {
    width: 4px;
}

QSplitter::handle:vertical {
    height: 4px;
}

QSplitter::handle:hover {
    background-color: #2d6ae0;
}

/* ==================== GROUP BOX ==================== */
QGroupBox {
    border: 1px solid #2d3139;
    border-radius: 6px;
    margin-top: 16px;
    padding-top: 12px;
    font-weight: 600;
    color: #9ea3b0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    left: 12px;
    color: #6b8cda;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ==================== PROGRESS BAR ==================== */
QProgressBar {
    background-color: #252830;
    border: none;
    border-radius: 3px;
    height: 6px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #2d6ae0;
    border-radius: 3px;
}

QProgressBar[warning="true"]::chunk {
    background-color: #f39c12;
}

QProgressBar[critical="true"]::chunk {
    background-color: #e74c3c;
}

/* ==================== TOOLTIP ==================== */
QToolTip {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #2d6ae0;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}

/* ==================== MENU ==================== */
QMenu {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #2d3139;
    border-radius: 6px;
    padding: 4px;
}

QMenu::item {
    padding: 8px 24px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #2d4a8e;
}

QMenu::separator {
    height: 1px;
    background-color: #2d3139;
    margin: 4px 8px;
}

/* ==================== STATUS BAR ==================== */
QStatusBar {
    background-color: #252830;
    color: #9ea3b0;
    border-top: 1px solid #2d3139;
    font-size: 12px;
}

QStatusBar::item {
    border: none;
}

/* ==================== FRAME ==================== */
QFrame[frameShape="4"] {  /* HLine */
    background-color: #2d3139;
    max-height: 1px;
    border: none;
}

QFrame[frameShape="5"] {  /* VLine */
    background-color: #2d3139;
    max-width: 1px;
    border: none;
}

/* ==================== CARD WIDGET ==================== */
QFrame#card {
    background-color: #22252d;
    border: 1px solid #2d3139;
    border-radius: 8px;
}

QFrame#card_highlight {
    background-color: #22252d;
    border: 1px solid #2d6ae0;
    border-radius: 8px;
}

/* ==================== SPIN BOX ==================== */
QSpinBox {
    background-color: #252830;
    color: #e0e0e0;
    border: 1px solid #3d4250;
    border-radius: 4px;
    padding: 5px 8px;
}

QSpinBox:focus {
    border: 1px solid #2d6ae0;
}

/* ==================== CHECK BOX ==================== */
QCheckBox {
    color: #e0e0e0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px solid #3d4250;
    border-radius: 3px;
    background-color: #252830;
}

QCheckBox::indicator:checked {
    background-color: #2d6ae0;
    border-color: #2d6ae0;
}

/* ==================== MESSAGE BOX ==================== */
QMessageBox {
    background-color: #1e2128;
}

QMessageBox QLabel {
    color: #e0e0e0;
    font-size: 13px;
}

/* ==================== DOCK WIDGET ==================== */
QDockWidget {
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}

QDockWidget::title {
    background-color: #252830;
    padding: 8px 10px;
    font-weight: 600;
    color: #9ea3b0;
}
"""


STATUS_COLORS = {
    "Running": "#27ae60",
    "Pending": "#f39c12",
    "Failed": "#e74c3c",
    "Succeeded": "#27ae60",
    "Unknown": "#9ea3b0",
    "CrashLoopBackOff": "#e74c3c",
    "Error": "#e74c3c",
    "Terminating": "#f39c12",
    "ContainerCreating": "#3498db",
    "ImagePullBackOff": "#e74c3c",
    "OOMKilled": "#e74c3c",
    "Completed": "#27ae60",
    "Available": "#27ae60",
    "Degraded": "#e74c3c",
    "Active": "#27ae60",
    "Idle": "#9ea3b0",
    "Ready": "#27ae60",
    "Warning": "#f39c12",
    "Normal": "#27ae60",
}


def get_status_color(status: str) -> str:
    return STATUS_COLORS.get(status, "#9ea3b0")
