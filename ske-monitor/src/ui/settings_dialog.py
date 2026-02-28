"""
Settings Dialog for SKE Monitor.
Allows editing cluster and vault credentials at runtime.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTabWidget, QWidget, QFormLayout,
    QDialogButtonBox, QGroupBox, QSpinBox, QCheckBox
)
from PyQt6.QtCore import Qt


class SettingsDialog(QDialog):
    """Settings dialog for configuring cluster and vault credentials."""

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Settings")
        self.setMinimumSize(600, 450)
        self.setModal(True)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 16)
        layout.setSpacing(0)

        # Title bar
        title_bar = QWidget()
        title_bar.setStyleSheet("background-color: #252830; border-bottom: 1px solid #2d3139;")
        title_bar.setFixedHeight(48)
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(16, 0, 16, 0)
        title = QLabel("Settings")
        title.setStyleSheet("font-size: 15px; font-weight: 700; color: #e0e0e0; background: transparent;")
        tb_layout.addWidget(title)
        layout.addWidget(title_bar)

        tabs = QTabWidget()
        tabs.setContentsMargins(16, 16, 16, 0)
        layout.addWidget(tabs, 1)

        # Cluster tab
        clusters_widget = self._build_clusters_tab()
        tabs.addTab(clusters_widget, "Clusters")

        # Vault tab
        vault_widget = self._build_vault_tab()
        tabs.addTab(vault_widget, "Vault")

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(16, 0, 16, 0)
        btn_layout.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        save_btn = QPushButton("Save & Restart")
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _build_clusters_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        clusters = self.config.get("clusters", {}).get("clusters", [])
        self._cluster_fields = []

        for cluster in clusters:
            group = QGroupBox(cluster.get("name", "Cluster"))
            form = QFormLayout(group)
            form.setSpacing(8)

            pw_field = QLineEdit()
            pw_field.setEchoMode(QLineEdit.EchoMode.Password)
            pw_field.setPlaceholderText("Enter password (leave blank to keep current)")
            form.addRow("Password:", pw_field)

            self._cluster_fields.append({
                "id": cluster.get("id"),
                "password": pw_field,
            })
            layout.addWidget(group)

        layout.addStretch()
        return widget

    def _build_vault_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        vault_cfg = self.config.get("vault", {}).get("vault", {})
        group = QGroupBox("Vault Connection")
        form = QFormLayout(group)
        form.setSpacing(8)

        self._vault_role_id = QLineEdit()
        self._vault_role_id.setPlaceholderText("Vault Role ID")
        self._vault_role_id.setText(vault_cfg.get("role_id", ""))
        form.addRow("Role ID:", self._vault_role_id)

        self._vault_secret_id = QLineEdit()
        self._vault_secret_id.setEchoMode(QLineEdit.EchoMode.Password)
        self._vault_secret_id.setPlaceholderText("Vault Secret ID")
        form.addRow("Secret ID:", self._vault_secret_id)

        layout.addWidget(group)
        layout.addStretch()
        return widget

    def get_updated_values(self) -> dict:
        """Return dict of updated values to apply."""
        result = {"clusters": {}, "vault": {}}
        for f in self._cluster_fields:
            pw = f["password"].text()
            if pw:
                result["clusters"][f["id"]] = {"password": pw}
        role_id = self._vault_role_id.text()
        secret_id = self._vault_secret_id.text()
        if role_id:
            result["vault"]["role_id"] = role_id
        if secret_id:
            result["vault"]["secret_id"] = secret_id
        return result
