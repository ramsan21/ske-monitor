"""
Vault Secrets Tab for SKE Monitor.
Displays database credentials from HashiCorp Vault with password rotation.
"""

import logging
from typing import List, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QGridLayout, QScrollArea, QMessageBox,
    QSizePolicy, QDialog, QDialogButtonBox, QTextEdit,
    QLineEdit, QSpacerItem
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor

from .widgets import (
    SectionHeader, Separator, CopyablePasswordField,
    ConnectedBadge, LoadingSpinner, MetricCard
)
from ..core.vault_client import VaultClient, DBCredential

logger = logging.getLogger(__name__)


class VaultFetchWorker(QThread):
    """Background worker to fetch all Vault credentials."""

    cred_ready = pyqtSignal(object)   # DBCredential
    all_done = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, vault_client: VaultClient):
        super().__init__()
        self.vault_client = vault_client

    def run(self):
        try:
            credentials = self.vault_client.get_all_credentials()
            for cred in credentials:
                self.cred_ready.emit(cred)
            self.all_done.emit()
        except Exception as e:
            self.error.emit(str(e))


class VaultRotateWorker(QThread):
    """Background worker to rotate a Vault password."""

    done = pyqtSignal(dict)  # {"success": bool, "message": str}

    def __init__(self, vault_client: VaultClient, cred_id: str, path: str):
        super().__init__()
        self.vault_client = vault_client
        self.cred_id = cred_id
        self.path = path

    def run(self):
        result = self.vault_client.rotate_password(self.cred_id, self.path)
        self.done.emit(result)


class CredentialCard(QFrame):
    """A card widget showing one database credential."""

    rotate_requested = pyqtSignal(str, str)  # cred_id, path

    def __init__(self, cred: DBCredential, parent=None):
        super().__init__(parent)
        self.cred = cred
        self.setObjectName("card")
        self.setMinimumHeight(200)
        self._setup_ui()
        self.update_credential(cred)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        header.setSpacing(10)

        self.title_label = QLabel()
        self.title_label.setStyleSheet(
            "font-size: 15px; font-weight: 700; color: #e0e0e0; background: transparent;"
        )
        header.addWidget(self.title_label)

        header.addStretch()

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("font-size: 12px; background: transparent;")
        header.addWidget(self.status_dot)

        self.status_label = QLabel()
        self.status_label.setStyleSheet("font-size: 11px; background: transparent; color: #9ea3b0;")
        header.addWidget(self.status_label)

        layout.addLayout(header)

        self.desc_label = QLabel()
        self.desc_label.setStyleSheet("color: #9ea3b0; font-size: 12px; background: transparent;")
        layout.addWidget(self.desc_label)

        layout.addWidget(self._hline())

        # Connection grid
        grid = QGridLayout()
        grid.setSpacing(8)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)

        fields = [
            ("Host", "host_val"),
            ("Service / SID", "service_val"),
            ("Port", "port_val"),
            ("User ID", "userid_val"),
        ]

        for i, (label_text, attr_name) in enumerate(fields):
            row, col = i // 2, (i % 2) * 2
            lbl = QLabel(label_text + ":")
            lbl.setStyleSheet(
                "color: #9ea3b0; font-size: 12px; font-weight: 500; background: transparent;"
            )
            lbl.setFixedWidth(110)

            val = QLineEdit()
            val.setReadOnly(True)
            val.setStyleSheet("""
                QLineEdit {
                    background-color: #1a1d23;
                    color: #e0e0e0;
                    border: 1px solid #2d3139;
                    border-radius: 4px;
                    padding: 5px 8px;
                    font-size: 12px;
                    selection-background-color: #2d4a8e;
                }
            """)
            setattr(self, attr_name, val)
            grid.addWidget(lbl, row, col)
            grid.addWidget(val, row, col + 1)

        layout.addLayout(grid)

        # Password row
        pw_row = QHBoxLayout()
        pw_row.setSpacing(10)
        pw_label = QLabel("Password:")
        pw_label.setFixedWidth(110)
        pw_label.setStyleSheet("color: #9ea3b0; font-size: 12px; font-weight: 500; background: transparent;")
        pw_row.addWidget(pw_label)

        self.password_field = CopyablePasswordField()
        pw_row.addWidget(self.password_field, 1)
        layout.addLayout(pw_row)

        layout.addWidget(self._hline())

        # Footer: metadata + rotate button
        footer = QHBoxLayout()
        footer.setSpacing(12)

        self.rotation_info = QLabel()
        self.rotation_info.setStyleSheet("color: #6a7080; font-size: 11px; background: transparent;")
        footer.addWidget(self.rotation_info)

        footer.addStretch()

        self.reload_btn = QPushButton("Reload")
        self.reload_btn.setObjectName("secondary")
        self.reload_btn.setFixedHeight(28)
        self.reload_btn.setFixedWidth(70)
        self.reload_btn.clicked.connect(self._on_reload)
        footer.addWidget(self.reload_btn)

        self.rotate_btn = QPushButton("Rotate Password")
        self.rotate_btn.setObjectName("danger")
        self.rotate_btn.setFixedHeight(28)
        self.rotate_btn.setToolTip("Rotate this database password in Vault")
        self.rotate_btn.clicked.connect(self._on_rotate_clicked)
        footer.addWidget(self.rotate_btn)

        layout.addLayout(footer)

        # Error label
        self.error_label = QLabel()
        self.error_label.setStyleSheet(
            "color: #e74c3c; font-size: 11px; background: transparent; padding: 4px 0;"
        )
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        layout.addWidget(self.error_label)

    def _hline(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #2d3139; max-height: 1px; border: none;")
        return line

    def update_credential(self, cred: DBCredential):
        self.cred = cred
        self.title_label.setText(cred.display_name)
        self.desc_label.setText(cred.description or cred.path)

        if cred.error:
            self.status_dot.setStyleSheet("font-size: 12px; color: #e74c3c; background: transparent;")
            self.status_label.setText("Error")
            self.error_label.setText(f"Error: {cred.error}")
            self.error_label.show()
            self.setStyleSheet("QFrame#card { border: 1px solid #c0392b; border-radius: 8px; background-color: #22252d; }")
        elif cred.loaded:
            self.status_dot.setStyleSheet("font-size: 12px; color: #27ae60; background: transparent;")
            self.status_label.setText("Loaded")
            self.error_label.hide()
            self.setStyleSheet("")
        else:
            self.status_dot.setStyleSheet("font-size: 12px; color: #9ea3b0; background: transparent;")
            self.status_label.setText("Not loaded")
            self.error_label.hide()

        self.host_val.setText(cred.host or "—")
        self.service_val.setText(cred.service or "—")
        self.port_val.setText(cred.port or "1521")
        self.userid_val.setText(cred.username or "—")
        self.password_field.set_password(cred.password)

        # Rotation info
        rotation_parts = []
        if cred.last_rotation:
            rotation_parts.append(f"Last rotated: {cred.last_rotation[:19]}")
        if cred.rotation_period:
            days = cred.rotation_period // 86400
            rotation_parts.append(f"Period: {days}d")
        if cred.ttl:
            rotation_parts.append(f"TTL: {cred.ttl}s")
        self.rotation_info.setText("  |  ".join(rotation_parts) if rotation_parts else "")

    def set_loading(self, loading: bool):
        self.reload_btn.setEnabled(not loading)
        self.rotate_btn.setEnabled(not loading)
        if loading:
            self.reload_btn.setText("...")
        else:
            self.reload_btn.setText("Reload")

    def _on_rotate_clicked(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Confirm Password Rotation")
        msg.setText(
            f"Are you sure you want to rotate the password for\n"
            f"<b>{self.cred.display_name}</b>?\n\n"
            f"This will change the database password in Vault immediately."
        )
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel
        )
        msg.setDefaultButton(QMessageBox.StandardButton.Cancel)
        ret = msg.exec()
        if ret == QMessageBox.StandardButton.Yes:
            self.rotate_requested.emit(self.cred.cred_id, self.cred.path)

    def _on_reload(self):
        self.reload_requested = getattr(self, "reload_requested", None)
        if hasattr(self, "_reload_cb") and self._reload_cb:
            self._reload_cb(self.cred.cred_id)

    def set_reload_callback(self, cb):
        self._reload_cb = cb


class VaultStatusBar(QFrame):
    """Top status bar for the Vault tab."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #252830; border-bottom: 1px solid #2d3139;")
        self.setFixedHeight(56)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(12)

        vault_icon = QLabel("")
        vault_icon.setFont(QFont("Segoe UI Emoji", 16))
        vault_icon.setStyleSheet("background: transparent; color: #f5a623;")
        layout.addWidget(vault_icon)

        self.vault_url_label = QLabel("Vault: Not configured")
        self.vault_url_label.setStyleSheet(
            "color: #9ea3b0; font-size: 13px; background: transparent; font-weight: 500;"
        )
        layout.addWidget(self.vault_url_label)

        layout.addWidget(self._vline())

        self.conn_badge = ConnectedBadge(False, "Disconnected")
        self.conn_badge.setStyleSheet("background: transparent;")
        layout.addWidget(self.conn_badge)

        layout.addWidget(self._vline())

        self.last_refresh_label = QLabel("Never refreshed")
        self.last_refresh_label.setStyleSheet("color: #6a7080; font-size: 11px; background: transparent;")
        layout.addWidget(self.last_refresh_label)

        layout.addStretch()

        self.spinner = LoadingSpinner()
        self.spinner.hide()
        layout.addWidget(self.spinner)

        self.refresh_all_btn = QPushButton("Refresh All")
        self.refresh_all_btn.setFixedHeight(30)
        layout.addWidget(self.refresh_all_btn)

    def _vline(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet("background-color: #2d3139; max-width: 1px; min-width: 1px;")
        return line

    def set_connected(self, connected: bool, url: str = ""):
        self.conn_badge.set_connected(connected)
        if url:
            self.vault_url_label.setText(f"Vault: {url}")
        status_text = "Connected" if connected else "Disconnected"
        # Update conn_badge text
        self.conn_badge.setToolTip(status_text)

    def set_loading(self, loading: bool):
        if loading:
            self.spinner.start()
            self.refresh_all_btn.setEnabled(False)
            self.refresh_all_btn.setText("Loading...")
        else:
            self.spinner.stop()
            self.refresh_all_btn.setEnabled(True)
            self.refresh_all_btn.setText("Refresh All")

    def update_last_refresh(self, ts: str):
        self.last_refresh_label.setText(f"Updated: {ts}")


class VaultSecretsTab(QWidget):
    """Main Vault Secrets tab with credential cards."""

    def __init__(self, vault_client: VaultClient, vault_config: dict, parent=None):
        super().__init__(parent)
        self.vault_client = vault_client
        self.vault_config = vault_config
        self._workers: List[QThread] = []
        self._cred_cards: dict = {}  # cred_id -> CredentialCard
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Status bar
        self.status_bar = VaultStatusBar()
        self.status_bar.refresh_all_btn.clicked.connect(self.refresh_all)
        vault_endpoint = self.vault_config.get("endpoint", "")
        self.status_bar.vault_url_label.setText(f"Vault: {vault_endpoint}")
        layout.addWidget(self.status_bar)

        # Auth config info bar
        config_bar = QFrame()
        config_bar.setStyleSheet("background-color: #1e2128; border-bottom: 1px solid #2d3139;")
        config_bar.setFixedHeight(36)
        config_layout = QHBoxLayout(config_bar)
        config_layout.setContentsMargins(16, 0, 16, 0)
        config_layout.setSpacing(16)

        config_layout.addWidget(self._info_chip("Auth", "AppRole"))
        config_layout.addWidget(self._info_chip("Mount", self.vault_config.get("mount", "scb")))

        # Role ID hint (partial)
        role_id = self.vault_config.get("role_id", "")
        if role_id and not role_id.startswith("${"):
            hint = role_id[:8] + "..." if len(role_id) > 8 else role_id
        else:
            hint = "from env"
        config_layout.addWidget(self._info_chip("Role ID", hint))
        config_layout.addStretch()
        layout.addWidget(config_bar)

        # Scroll area for credential cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: #1a1d23; }")

        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background-color: #1a1d23;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(20, 20, 20, 20)
        self.cards_layout.setSpacing(16)

        # Header
        header_row = QHBoxLayout()
        header_label = QLabel("Database Credentials")
        header_label.setStyleSheet(
            "font-size: 18px; font-weight: 700; color: #e0e0e0; background: transparent;"
        )
        header_row.addWidget(header_label)
        header_row.addStretch()
        cred_count = len(self.vault_config.get("db_credentials", []))
        count_label = QLabel(f"{cred_count} credential{'s' if cred_count != 1 else ''} configured")
        count_label.setStyleSheet("color: #9ea3b0; font-size: 13px; background: transparent;")
        header_row.addWidget(count_label)
        self.cards_layout.addLayout(header_row)
        self.cards_layout.addWidget(self._hline())

        # Placeholder cards (unloaded)
        for cred_cfg in self.vault_config.get("db_credentials", []):
            from ..core.vault_client import DBCredential
            placeholder = DBCredential(
                cred_id=cred_cfg.get("id", ""),
                display_name=cred_cfg.get("display_name", ""),
                description=cred_cfg.get("description", ""),
                path=cred_cfg.get("path", ""),
            )
            card = CredentialCard(placeholder)
            card.rotate_requested.connect(self._on_rotate_requested)
            card.set_reload_callback(self._reload_single)
            self._cred_cards[placeholder.cred_id] = card
            self.cards_layout.addWidget(card)

        self.cards_layout.addStretch()
        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll, 1)

        # Bottom status
        self.bottom_bar = QFrame()
        self.bottom_bar.setStyleSheet("background-color: #1e2128; border-top: 1px solid #2d3139;")
        self.bottom_bar.setFixedHeight(32)
        bb_layout = QHBoxLayout(self.bottom_bar)
        bb_layout.setContentsMargins(16, 0, 16, 0)
        self.bottom_msg = QLabel("")
        self.bottom_msg.setStyleSheet("color: #9ea3b0; font-size: 11px; background: transparent;")
        bb_layout.addWidget(self.bottom_msg)
        layout.addWidget(self.bottom_bar)

    def _info_chip(self, key: str, value: str) -> QFrame:
        f = QFrame()
        f.setStyleSheet(
            "QFrame { background-color: #252830; border: 1px solid #2d3139; "
            "border-radius: 4px; }"
        )
        row = QHBoxLayout(f)
        row.setContentsMargins(8, 3, 8, 3)
        row.setSpacing(6)
        k = QLabel(key + ":")
        k.setStyleSheet("color: #6b8cda; font-size: 11px; font-weight: 600; background: transparent;")
        v = QLabel(value)
        v.setStyleSheet("color: #c0c4d0; font-size: 11px; background: transparent;")
        row.addWidget(k)
        row.addWidget(v)
        return f

    def _hline(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #2d3139; max-height: 1px; border: none;")
        return line

    def refresh_all(self):
        """Authenticate to Vault and fetch all credentials."""
        self.status_bar.set_loading(True)
        self.bottom_msg.setText("Authenticating to Vault...")
        self.bottom_msg.setStyleSheet("color: #9ea3b0; font-size: 11px; background: transparent;")

        worker = VaultFetchWorker(self.vault_client)
        worker.cred_ready.connect(self._on_cred_ready)
        worker.all_done.connect(self._on_all_done)
        worker.error.connect(self._on_fetch_error)
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        worker.start()

    def _reload_single(self, cred_id: str):
        """Reload a single credential."""
        card = self._cred_cards.get(cred_id)
        if not card:
            return
        card.set_loading(True)

        # Find config for this cred
        cred_cfg = next(
            (c for c in self.vault_config.get("db_credentials", []) if c.get("id") == cred_id),
            None
        )
        if not cred_cfg:
            return

        class SingleWorker(QThread):
            done = pyqtSignal(object)

            def __init__(self, vc, cfg):
                super().__init__()
                self.vc = vc
                self.cfg = cfg

            def run(self):
                cred = self.vc.get_credential(self.cfg)
                self.done.emit(cred)

        worker = SingleWorker(self.vault_client, cred_cfg)
        worker.done.connect(lambda c: (card.update_credential(c), card.set_loading(False)))
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        worker.start()

    def _on_cred_ready(self, cred: DBCredential):
        card = self._cred_cards.get(cred.cred_id)
        if card:
            card.update_credential(cred)

    def _on_all_done(self):
        from datetime import datetime
        self.status_bar.set_loading(False)
        self.status_bar.set_connected(True, self.vault_config.get("endpoint", ""))
        ts = datetime.now().strftime("%H:%M:%S")
        self.status_bar.update_last_refresh(ts)
        self.bottom_msg.setText(f"All credentials loaded at {ts}")
        self.bottom_msg.setStyleSheet("color: #27ae60; font-size: 11px; background: transparent;")

    def _on_fetch_error(self, error: str):
        self.status_bar.set_loading(False)
        self.status_bar.set_connected(False)
        self.bottom_msg.setText(f"Error: {error}")
        self.bottom_msg.setStyleSheet("color: #e74c3c; font-size: 11px; background: transparent;")

    def _on_rotate_requested(self, cred_id: str, path: str):
        card = self._cred_cards.get(cred_id)
        if card:
            card.set_loading(True)
        self.bottom_msg.setText(f"Rotating password for {cred_id}...")
        self.bottom_msg.setStyleSheet("color: #f39c12; font-size: 11px; background: transparent;")

        worker = VaultRotateWorker(self.vault_client, cred_id, path)
        worker.done.connect(lambda result: self._on_rotate_done(cred_id, result))
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        worker.start()

    def _on_rotate_done(self, cred_id: str, result: dict):
        card = self._cred_cards.get(cred_id)
        if card:
            card.set_loading(False)

        if result.get("success"):
            self.bottom_msg.setText(f"Password rotated for {cred_id}. Reloading...")
            self.bottom_msg.setStyleSheet("color: #27ae60; font-size: 11px; background: transparent;")
            # Auto-reload the credential after rotation
            QTimer.singleShot(1500, lambda: self._reload_single(cred_id))
        else:
            error = result.get("error", "Unknown error")
            self.bottom_msg.setText(f"Rotation failed: {error}")
            self.bottom_msg.setStyleSheet("color: #e74c3c; font-size: 11px; background: transparent;")
            QMessageBox.critical(
                self, "Rotation Failed",
                f"Failed to rotate password for {cred_id}:\n{error}"
            )

    def _cleanup_worker(self, worker: QThread):
        if worker in self._workers:
            self._workers.remove(worker)
