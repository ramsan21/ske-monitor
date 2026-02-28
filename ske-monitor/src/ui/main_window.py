"""
Main Application Window for SKE Monitor.
Combines cluster monitoring and vault secrets tabs.
"""

import logging
import os
import sys
from datetime import datetime
from typing import List, Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QTabWidget, QStatusBar,
    QToolBar, QMessageBox, QApplication, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QAction, QKeySequence

from .styles import DARK_STYLESHEET
from .cluster_tab import ClusterMonitorTab
from .vault_tab import VaultSecretsTab
from .settings_dialog import SettingsDialog
from ..core.k8s_client import SKEClusterClient
from ..core.vault_client import VaultClient
from ..core.config_loader import load_config

logger = logging.getLogger(__name__)

APP_TITLE = "SKE Monitor"
APP_VERSION = "1.0.0"


class TitleBar(QFrame):
    """Custom title bar with app name, version, and cluster status pills."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "QFrame { background-color: #16181e; border-bottom: 1px solid #2d3139; }"
        )
        self.setFixedHeight(50)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(16)

        # App icon + name
        icon_lbl = QLabel("")
        icon_lbl.setFont(QFont("Segoe UI Emoji", 18))
        icon_lbl.setStyleSheet("background: transparent; color: #2d6ae0;")
        layout.addWidget(icon_lbl)

        app_name = QLabel(APP_TITLE)
        app_name.setStyleSheet(
            "font-size: 16px; font-weight: 700; color: #ffffff; background: transparent;"
        )
        layout.addWidget(app_name)

        version = QLabel(f"v{APP_VERSION}")
        version.setStyleSheet(
            "font-size: 11px; color: #6a7080; background: transparent; font-weight: 500;"
        )
        layout.addWidget(version)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("background-color: #2d3139; max-width: 1px;")
        layout.addWidget(sep)

        # Cluster status pills container
        self.pills_layout = QHBoxLayout()
        self.pills_layout.setSpacing(8)
        layout.addLayout(self.pills_layout)

        layout.addStretch()

        # Clock
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet(
            "font-size: 12px; color: #9ea3b0; background: transparent; font-family: monospace;"
        )
        layout.addWidget(self.clock_label)
        self._update_clock()
        timer = QTimer(self)
        timer.timeout.connect(self._update_clock)
        timer.start(1000)

    def _update_clock(self):
        self.clock_label.setText(datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))

    def add_cluster_pill(self, name: str, connected: bool = False) -> "ClusterPill":
        pill = ClusterPill(name, connected)
        self.pills_layout.addWidget(pill)
        return pill


class ClusterPill(QFrame):
    """Small cluster status pill in title bar."""

    def __init__(self, name: str, connected: bool = False, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QFrame { border-radius: 12px; padding: 2px 4px; }")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 10, 3)
        layout.setSpacing(5)

        self.dot = QLabel("●")
        self.dot.setStyleSheet("font-size: 10px; background: transparent;")
        layout.addWidget(self.dot)

        self.name_lbl = QLabel(name)
        self.name_lbl.setStyleSheet("font-size: 11px; font-weight: 600; background: transparent;")
        layout.addWidget(self.name_lbl)

        self.set_connected(connected)

    def set_connected(self, connected: bool, error: str = ""):
        if error:
            color = "#e74c3c"
            bg = "#3a1a1a"
        elif connected:
            color = "#27ae60"
            bg = "#1a2e1a"
        else:
            color = "#9ea3b0"
            bg = "#252830"
        self.dot.setStyleSheet(f"font-size: 10px; color: {color}; background: transparent;")
        self.name_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {color}; background: transparent;")
        self.setStyleSheet(
            f"QFrame {{ border-radius: 12px; background-color: {bg}; "
            f"border: 1px solid {color}44; }}"
        )


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self, config: dict):
        super().__init__()
        self.config = config
        self._cluster_pills: List[ClusterPill] = []
        self._cluster_clients: List[SKEClusterClient] = []
        self._vault_client: Optional[VaultClient] = None

        self._init_clients()
        self._setup_window()
        self._setup_ui()
        self._setup_menu()
        self._setup_statusbar()

        # Connect clusters on startup
        QTimer.singleShot(300, self._connect_on_startup)

    def _init_clients(self):
        clusters_config = self.config.get("clusters", {}).get("clusters", [])
        for cluster_cfg in clusters_config:
            client = SKEClusterClient(cluster_cfg)
            self._cluster_clients.append(client)
            logger.info(f"Initialized client for {client.cluster_name}")

        vault_config = self.config.get("vault", {}).get("vault", {})
        if vault_config:
            self._vault_client = VaultClient(vault_config)
            logger.info("Initialized Vault client")

    def _setup_window(self):
        self.setWindowTitle(f"{APP_TITLE} v{APP_VERSION}")
        self.setMinimumSize(1200, 750)
        self.resize(1440, 900)
        self.setStyleSheet(DARK_STYLESHEET)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Custom title bar
        self.title_bar = TitleBar()
        main_layout.addWidget(self.title_bar)

        # Add cluster pills
        for client in self._cluster_clients:
            pill = self.title_bar.add_cluster_pill(client.cluster_name, False)
            self._cluster_pills.append(pill)

        # Main tabs
        self.main_tabs = QTabWidget()
        self.main_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1a1d23;
            }
            QTabBar::tab {
                background-color: #1e2128;
                color: #9ea3b0;
                padding: 10px 20px;
                margin-right: 1px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-size: 13px;
                font-weight: 500;
                min-width: 120px;
                border-bottom: 2px solid transparent;
            }
            QTabBar::tab:selected {
                background-color: #22252d;
                color: #ffffff;
                border-bottom: 2px solid #2d6ae0;
                font-weight: 600;
            }
            QTabBar::tab:hover:!selected {
                background-color: #22252d;
                color: #c0c4d0;
            }
        """)
        main_layout.addWidget(self.main_tabs, 1)

        # Tab 1: Cluster Monitor
        self.cluster_tab = ClusterMonitorTab(self._cluster_clients)
        self.main_tabs.addTab(self.cluster_tab, "  Cluster Monitor")

        # Tab 2: Vault Secrets
        if self._vault_client:
            vault_config = self.config.get("vault", {}).get("vault", {})
            self.vault_tab = VaultSecretsTab(self._vault_client, vault_config)
            self.main_tabs.addTab(self.vault_tab, "  Vault Secrets")
        else:
            placeholder = QLabel("Vault not configured. Check vault.yaml")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("color: #9ea3b0; font-size: 14px;")
            self.main_tabs.addTab(placeholder, "  Vault Secrets")

    def _setup_menu(self):
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #16181e;
                color: #9ea3b0;
                border-bottom: 1px solid #2d3139;
                padding: 2px;
            }
            QMenuBar::item:selected {
                background-color: #2d3139;
                color: #e0e0e0;
                border-radius: 4px;
            }
        """)

        # File menu
        file_menu = menubar.addMenu("File")

        settings_action = QAction("Settings", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self._open_settings)
        file_menu.addAction(settings_action)

        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu("View")

        refresh_action = QAction("Refresh All", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._refresh_all)
        view_menu.addAction(refresh_action)

        # Help menu
        help_menu = menubar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet(
            "QStatusBar { background-color: #16181e; color: #6a7080; "
            "border-top: 1px solid #2d3139; font-size: 11px; }"
        )

        self.status_bar.showMessage(f"{APP_TITLE} v{APP_VERSION}  |  Initializing...")

        self._status_cluster_labels: List[QLabel] = []
        for client in self._cluster_clients:
            lbl = QLabel(f"  {client.cluster_name}: Connecting...  ")
            lbl.setStyleSheet("color: #9ea3b0; font-size: 11px;")
            self.status_bar.addPermanentWidget(lbl)
            self._status_cluster_labels.append(lbl)

    def _connect_on_startup(self):
        """Connect all clusters and vault in background."""
        import threading

        def connect_cluster(idx: int, client: SKEClusterClient):
            connected = client.connect()
            pill = self._cluster_pills[idx] if idx < len(self._cluster_pills) else None
            status_lbl = self._status_cluster_labels[idx] if idx < len(self._status_cluster_labels) else None

            def update_ui():
                if pill:
                    pill.set_connected(connected, client.error_message if not connected else "")
                if status_lbl:
                    if connected:
                        status_lbl.setText(f"  {client.cluster_name}: Connected  ")
                        status_lbl.setStyleSheet("color: #27ae60; font-size: 11px;")
                    else:
                        status_lbl.setText(f"  {client.cluster_name}: Error  ")
                        status_lbl.setStyleSheet("color: #e74c3c; font-size: 11px;")

            QTimer.singleShot(0, update_ui)

        for i, client in enumerate(self._cluster_clients):
            t = threading.Thread(target=connect_cluster, args=(i, client), daemon=True)
            t.start()

        # Connect to vault
        def connect_vault():
            if self._vault_client:
                self._vault_client.authenticate()

        t = threading.Thread(target=connect_vault, daemon=True)
        t.start()

        # Trigger initial data load
        QTimer.singleShot(2000, self._initial_load)

    def _initial_load(self):
        self.cluster_tab.connect_all()
        self.status_bar.showMessage(
            f"{APP_TITLE} v{APP_VERSION}  |  Ready  |  Auto-refresh: 30s"
        )

    def _refresh_all(self):
        self.cluster_tab.refresh_all()
        self.status_bar.showMessage(
            f"Refreshed at {datetime.now().strftime('%H:%M:%S')}"
        )

    def _open_settings(self):
        dialog = SettingsDialog(self.config, self)
        if dialog.exec():
            values = dialog.get_updated_values()
            # Apply credential updates
            for cluster_id, updates in values.get("clusters", {}).items():
                for client in self._cluster_clients:
                    if client.cluster_id == cluster_id:
                        if "password" in updates:
                            client.password = updates["password"]
            vault_updates = values.get("vault", {})
            if self._vault_client:
                if "role_id" in vault_updates:
                    self._vault_client.role_id = vault_updates["role_id"]
                if "secret_id" in vault_updates:
                    self._vault_client.secret_id = vault_updates["secret_id"]
            self.status_bar.showMessage("Settings saved. Reconnecting...")
            QTimer.singleShot(500, self._connect_on_startup)

    def _show_about(self):
        QMessageBox.about(
            self,
            f"About {APP_TITLE}",
            f"<b>{APP_TITLE}</b> v{APP_VERSION}<br><br>"
            f"High-performance SKE cluster monitoring tool.<br>"
            f"Monitors Kubernetes workloads and retrieves<br>"
            f"database credentials from HashiCorp Vault.<br><br>"
            f"<small>Built with Python + PyQt6</small>",
        )

    def closeEvent(self, event):
        # Stop all auto-refresh timers
        for panel in self.cluster_tab.panels:
            panel.stop_auto_refresh()
        event.accept()
