"""
SKE Cluster Monitoring Tab.
Shows cluster summary, pods, deployments, jobs, cronjobs with live metrics.
"""

import logging
import threading
from typing import Dict, List, Optional, Any

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem,
    QSplitter, QTextEdit, QTabBar, QStackedWidget, QScrollArea,
    QHeaderView, QTreeWidget, QTreeWidgetItem, QApplication,
    QGridLayout, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import (
    Qt, QThread, pyqtSignal, QTimer, QSize, QSortFilterProxyModel
)
from PyQt6.QtGui import QColor, QFont, QIcon

from .widgets import (
    MetricCard, StatusBadge, SectionHeader, Separator,
    CopyablePasswordField, LoadingSpinner, ConnectedBadge
)
from .styles import get_status_color
from ..core.k8s_client import (
    SKEClusterClient, PodInfo, WorkloadInfo, ClusterSummary,
    format_cpu, format_memory
)

logger = logging.getLogger(__name__)


class ClusterWorker(QThread):
    """Background thread for fetching cluster data."""

    summary_ready = pyqtSignal(object)      # ClusterSummary
    pods_ready = pyqtSignal(str, list)      # namespace, [PodInfo]
    workloads_ready = pyqtSignal(str, str, list)  # namespace, kind, [WorkloadInfo]
    error = pyqtSignal(str)

    def __init__(self, client: SKEClusterClient, namespace: str, fetch_type: str = "all"):
        super().__init__()
        self.client = client
        self.namespace = namespace
        self.fetch_type = fetch_type
        self._running = True

    def run(self):
        try:
            if self.fetch_type in ("all", "summary"):
                summary = self.client.get_cluster_summary()
                self.summary_ready.emit(summary)

            if self.fetch_type in ("all", "pods") and self.namespace:
                pods = self.client.get_pods(self.namespace)
                self.pods_ready.emit(self.namespace, pods)

            if self.fetch_type in ("all", "workloads") and self.namespace:
                deps = self.client.get_deployments(self.namespace)
                self.workloads_ready.emit(self.namespace, "Deployment", deps)

                jobs = self.client.get_jobs(self.namespace)
                self.workloads_ready.emit(self.namespace, "Job", jobs)

                cronjobs = self.client.get_cronjobs(self.namespace)
                self.workloads_ready.emit(self.namespace, "CronJob", cronjobs)

                ssets = self.client.get_statefulsets(self.namespace)
                self.workloads_ready.emit(self.namespace, "StatefulSet", ssets)

        except Exception as e:
            self.error.emit(str(e))

    def stop(self):
        self._running = False


class PodDetailPanel(QWidget):
    """Detail panel shown when a pod is selected."""

    def __init__(self, client: SKEClusterClient, parent=None):
        super().__init__(parent)
        self.client = client
        self._current_pod: Optional[PodInfo] = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet("background-color: #252830; border-bottom: 1px solid #2d3139;")
        header.setFixedHeight(46)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(16, 0, 16, 0)

        self.pod_name_label = QLabel("Select a pod")
        self.pod_name_label.setStyleSheet(
            "font-size: 14px; font-weight: 600; color: #e0e0e0; background: transparent;"
        )
        h_layout.addWidget(self.pod_name_label)
        h_layout.addStretch()

        self.refresh_btn = QPushButton("Refresh Logs")
        self.refresh_btn.setObjectName("secondary")
        self.refresh_btn.setFixedHeight(28)
        self.refresh_btn.clicked.connect(self._refresh_logs)
        h_layout.addWidget(self.refresh_btn)

        layout.addWidget(header)

        # Sub-tabs
        self.sub_tabs = QTabBar()
        self.sub_tabs.addTab("Overview")
        self.sub_tabs.addTab("Current Logs")
        self.sub_tabs.addTab("Previous Logs")
        self.sub_tabs.addTab("Events")
        self.sub_tabs.addTab("Containers")
        self.sub_tabs.setStyleSheet(
            """
            QTabBar::tab {
                background-color: #1e2128;
                color: #9ea3b0;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: 500;
                min-width: 100px;
                border-bottom: 2px solid transparent;
            }
            QTabBar::tab:selected {
                color: #2d6ae0;
                border-bottom: 2px solid #2d6ae0;
                background-color: #1e2128;
            }
            QTabBar::tab:hover:!selected {
                color: #c0c4d0;
                background-color: #22252d;
            }
            """
        )
        self.sub_tabs.currentChanged.connect(self._on_subtab_changed)
        layout.addWidget(self.sub_tabs)

        # Content stack
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #1e2128;")
        layout.addWidget(self.stack, 1)

        # Page 0: Overview
        self.overview_widget = self._build_overview_page()
        self.stack.addWidget(self.overview_widget)

        # Page 1: Current Logs
        self.current_logs = QTextEdit()
        self.current_logs.setReadOnly(True)
        self.current_logs.setFont(QFont("Consolas", 11))
        self.current_logs.setPlaceholderText("Select a pod to view logs...")
        self.stack.addWidget(self.current_logs)

        # Page 2: Previous Logs
        self.previous_logs = QTextEdit()
        self.previous_logs.setReadOnly(True)
        self.previous_logs.setFont(QFont("Consolas", 11))
        self.previous_logs.setPlaceholderText("No previous container logs available...")
        self.stack.addWidget(self.previous_logs)

        # Page 3: Events
        self.events_table = QTableWidget(0, 5)
        self.events_table.setHorizontalHeaderLabels(["Type", "Reason", "Count", "Last Time", "Message"])
        self.events_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.events_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.events_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.events_table.verticalHeader().setVisible(False)
        self.stack.addWidget(self.events_table)

        # Page 4: Containers
        self.containers_tree = QTreeWidget()
        self.containers_tree.setHeaderLabels(["Container", "State", "Ready", "Restarts", "Image"])
        self.containers_tree.setAlternatingRowColors(True)
        self.stack.addWidget(self.containers_tree)

    def _build_overview_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: #1e2128; }")

        content = QWidget()
        content.setStyleSheet("background-color: #1e2128;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # Metrics row
        metrics_frame = QFrame()
        metrics_frame.setObjectName("card")
        metrics_layout = QGridLayout(metrics_frame)
        metrics_layout.setContentsMargins(16, 12, 16, 12)
        metrics_layout.setSpacing(16)

        self.ov_status = self._info_row("Status", "—")
        self.ov_node = self._info_row("Node", "—")
        self.ov_ip = self._info_row("Pod IP", "—")
        self.ov_started = self._info_row("Started", "—")
        self.ov_restarts = self._info_row("Restarts", "—")
        self.ov_restart_reason = self._info_row("Restart Reason", "—")
        self.ov_cpu_req = self._info_row("CPU Request", "—")
        self.ov_mem_req = self._info_row("Memory Request", "—")

        for i, row in enumerate([
            self.ov_status, self.ov_node, self.ov_ip, self.ov_started,
            self.ov_restarts, self.ov_restart_reason, self.ov_cpu_req, self.ov_mem_req
        ]):
            metrics_layout.addWidget(row[0], i // 2, (i % 2) * 2)
            metrics_layout.addWidget(row[1], i // 2, (i % 2) * 2 + 1)

        layout.addWidget(QLabel("Pod Details"))
        layout.addWidget(metrics_frame)

        # Conditions
        layout.addWidget(SectionHeader("Conditions"))
        self.conditions_table = QTableWidget(0, 4)
        self.conditions_table.setHorizontalHeaderLabels(["Type", "Status", "Reason", "Message"])
        self.conditions_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.conditions_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.conditions_table.setMaximumHeight(150)
        self.conditions_table.verticalHeader().setVisible(False)
        layout.addWidget(self.conditions_table)

        # Labels
        layout.addWidget(SectionHeader("Labels"))
        self.labels_tree = QTreeWidget()
        self.labels_tree.setHeaderLabels(["Key", "Value"])
        self.labels_tree.setMaximumHeight(120)
        self.labels_tree.setRootIsDecorated(False)
        layout.addWidget(self.labels_tree)

        layout.addStretch()
        scroll.setWidget(content)
        return scroll

    def _info_row(self, label_text: str, value_text: str):
        label = QLabel(label_text + ":")
        label.setStyleSheet("color: #9ea3b0; font-size: 12px; background: transparent; font-weight: 500;")
        label.setFixedWidth(120)
        value = QLabel(value_text)
        value.setStyleSheet("color: #e0e0e0; font-size: 12px; background: transparent;")
        return label, value

    def display_pod(self, pod: PodInfo):
        self._current_pod = pod
        self.pod_name_label.setText(f"  {pod.name}")

        # Overview
        color = get_status_color(pod.status)
        self.ov_status[1].setText(pod.status)
        self.ov_status[1].setStyleSheet(f"color: {color}; font-size: 12px; font-weight: 600; background: transparent;")
        self.ov_node[1].setText(pod.node)
        self.ov_ip[1].setText(pod.ip or "—")
        self.ov_started[1].setText(pod.start_time or "—")
        self.ov_restarts[1].setText(str(pod.restart_count))
        self.ov_restart_reason[1].setText(pod.restart_reason or "—")
        if pod.restart_reason:
            self.ov_restart_reason[1].setStyleSheet(
                "color: #e74c3c; font-size: 12px; font-weight: 600; background: transparent;"
            )
        else:
            self.ov_restart_reason[1].setStyleSheet("color: #e0e0e0; font-size: 12px; background: transparent;")
        self.ov_cpu_req[1].setText(pod.metrics.cpu_request or "—")
        self.ov_mem_req[1].setText(pod.metrics.memory_request or "—")

        # Conditions
        self.conditions_table.setRowCount(0)
        for cond in pod.conditions:
            row = self.conditions_table.rowCount()
            self.conditions_table.insertRow(row)
            self.conditions_table.setItem(row, 0, QTableWidgetItem(cond.get("type", "")))
            status_item = QTableWidgetItem(cond.get("status", ""))
            status_color = "#27ae60" if cond.get("status") == "True" else "#e74c3c"
            status_item.setForeground(QColor(status_color))
            self.conditions_table.setItem(row, 1, status_item)
            self.conditions_table.setItem(row, 2, QTableWidgetItem(cond.get("reason", "")))
            self.conditions_table.setItem(row, 3, QTableWidgetItem(cond.get("message", "")))

        # Labels
        self.labels_tree.clear()
        for k, v in (pod.labels or {}).items():
            item = QTreeWidgetItem([k, str(v)])
            self.labels_tree.addTopLevelItem(item)

        # Containers
        self.containers_tree.clear()
        for c in pod.containers:
            state = c.get("state", {})
            last_state = c.get("last_state", {})
            state_str = state.get("state", "Unknown")
            item = QTreeWidgetItem([
                c.get("name", ""),
                state_str,
                "Yes" if c.get("ready") else "No",
                str(c.get("restart_count", 0)),
                c.get("image", ""),
            ])
            color = get_status_color(state_str)
            item.setForeground(1, QColor(color))
            if last_state:
                last_item = QTreeWidgetItem(["  Last State", last_state.get("reason", ""), "", "", ""])
                last_item.setForeground(0, QColor("#9ea3b0"))
                item.addChild(last_item)
            self.containers_tree.addTopLevelItem(item)
        self.containers_tree.expandAll()

        # Auto-load logs if on log tab
        current_tab = self.sub_tabs.currentIndex()
        if current_tab == 1:
            self._load_current_logs()
        elif current_tab == 2:
            self._load_previous_logs()
        elif current_tab == 3:
            self._load_events()

    def _on_subtab_changed(self, index: int):
        self.stack.setCurrentIndex(index)
        if self._current_pod is None:
            return
        if index == 1 and not self.current_logs.toPlainText():
            self._load_current_logs()
        elif index == 2 and not self.previous_logs.toPlainText():
            self._load_previous_logs()
        elif index == 3 and self.events_table.rowCount() == 0:
            self._load_events()

    def _load_current_logs(self):
        if not self._current_pod:
            return
        self.current_logs.setPlainText("Loading logs...")
        pod = self._current_pod

        def fetch():
            logs = self.client.get_pod_logs(pod.namespace, pod.name, previous=False)
            return logs

        worker = LogFetchWorker(
            self.client, pod.namespace, pod.name, previous=False
        )
        worker.done.connect(lambda logs: self.current_logs.setPlainText(logs))
        worker.start()
        self._log_workers = getattr(self, "_log_workers", [])
        self._log_workers.append(worker)

    def _load_previous_logs(self):
        if not self._current_pod:
            return
        self.previous_logs.setPlainText("Loading previous logs...")
        pod = self._current_pod
        worker = LogFetchWorker(
            self.client, pod.namespace, pod.name, previous=True
        )
        worker.done.connect(lambda logs: self.previous_logs.setPlainText(logs))
        worker.start()
        self._log_workers = getattr(self, "_log_workers", [])
        self._log_workers.append(worker)

    def _load_events(self):
        if not self._current_pod:
            return
        pod = self._current_pod
        worker = EventFetchWorker(self.client, pod.namespace, pod.name)
        worker.done.connect(self._populate_events)
        worker.start()
        self._event_workers = getattr(self, "_event_workers", [])
        self._event_workers.append(worker)

    def _populate_events(self, events: list):
        self.events_table.setRowCount(0)
        for ev in events:
            row = self.events_table.rowCount()
            self.events_table.insertRow(row)
            type_item = QTableWidgetItem(ev.get("type", ""))
            if ev.get("type") == "Warning":
                type_item.setForeground(QColor("#f39c12"))
            else:
                type_item.setForeground(QColor("#27ae60"))
            self.events_table.setItem(row, 0, type_item)
            self.events_table.setItem(row, 1, QTableWidgetItem(ev.get("reason", "")))
            self.events_table.setItem(row, 2, QTableWidgetItem(str(ev.get("count", ""))))
            self.events_table.setItem(row, 3, QTableWidgetItem(ev.get("last_time", "")))
            self.events_table.setItem(row, 4, QTableWidgetItem(ev.get("message", "")))

    def _refresh_logs(self):
        idx = self.sub_tabs.currentIndex()
        if idx == 1:
            self.current_logs.clear()
            self._load_current_logs()
        elif idx == 2:
            self.previous_logs.clear()
            self._load_previous_logs()
        elif idx == 3:
            self.events_table.setRowCount(0)
            self._load_events()

    def clear(self):
        self._current_pod = None
        self.pod_name_label.setText("Select a pod")
        self.current_logs.clear()
        self.previous_logs.clear()
        self.events_table.setRowCount(0)
        self.containers_tree.clear()
        self.conditions_table.setRowCount(0)
        self.labels_tree.clear()


class LogFetchWorker(QThread):
    done = pyqtSignal(str)

    def __init__(self, client: SKEClusterClient, namespace: str, pod_name: str, previous: bool):
        super().__init__()
        self.client = client
        self.namespace = namespace
        self.pod_name = pod_name
        self.previous = previous

    def run(self):
        logs = self.client.get_pod_logs(self.namespace, self.pod_name, self.previous)
        self.done.emit(logs)


class EventFetchWorker(QThread):
    done = pyqtSignal(list)

    def __init__(self, client: SKEClusterClient, namespace: str, pod_name: str):
        super().__init__()
        self.client = client
        self.namespace = namespace
        self.pod_name = pod_name

    def run(self):
        events = self.client.get_pod_events(self.namespace, self.pod_name)
        self.done.emit(events)


class ClusterPanel(QWidget):
    """Panel showing all data for one cluster."""

    def __init__(self, cluster_client: SKEClusterClient, parent=None):
        super().__init__(parent)
        self.client = cluster_client
        self._workers: List[QThread] = []
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self.refresh)
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top bar
        top_bar = QFrame()
        top_bar.setStyleSheet("background-color: #252830; border-bottom: 1px solid #2d3139;")
        top_bar.setFixedHeight(56)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 0, 16, 0)
        top_layout.setSpacing(12)

        # Connection status
        self.conn_badge = ConnectedBadge(False, self.client.cluster_name)
        self.conn_badge.setStyleSheet("background: transparent;")
        top_layout.addWidget(self.conn_badge)

        top_layout.addWidget(self._vline())

        # Namespace selector
        ns_label = QLabel("Namespace:")
        ns_label.setStyleSheet("color: #9ea3b0; background: transparent; font-size: 12px;")
        top_layout.addWidget(ns_label)

        self.ns_combo = QComboBox()
        self.ns_combo.addItem("All Namespaces")
        for ns in self.client.namespaces:
            self.ns_combo.addItem(ns)
        self.ns_combo.setMinimumWidth(220)
        self.ns_combo.currentTextChanged.connect(self._on_namespace_changed)
        top_layout.addWidget(self.ns_combo)

        top_layout.addWidget(self._vline())

        # Last updated
        self.last_updated_label = QLabel("Never refreshed")
        self.last_updated_label.setStyleSheet("color: #9ea3b0; font-size: 11px; background: transparent;")
        top_layout.addWidget(self.last_updated_label)

        top_layout.addStretch()

        # Auto-refresh toggle
        self.auto_refresh_btn = QPushButton("Auto-Refresh: ON")
        self.auto_refresh_btn.setObjectName("secondary")
        self.auto_refresh_btn.setFixedHeight(30)
        self.auto_refresh_btn.setCheckable(True)
        self.auto_refresh_btn.setChecked(True)
        self.auto_refresh_btn.clicked.connect(self._toggle_auto_refresh)
        top_layout.addWidget(self.auto_refresh_btn)

        self.refresh_btn = QPushButton("Refresh Now")
        self.refresh_btn.setFixedHeight(30)
        self.refresh_btn.clicked.connect(self.refresh)
        top_layout.addWidget(self.refresh_btn)

        main_layout.addWidget(top_bar)

        # Metrics cards row
        metrics_bar = QFrame()
        metrics_bar.setStyleSheet("background-color: #1a1d23; border-bottom: 1px solid #2d3139;")
        metrics_bar.setFixedHeight(100)
        metrics_layout = QHBoxLayout(metrics_bar)
        metrics_layout.setContentsMargins(16, 8, 16, 8)
        metrics_layout.setSpacing(12)

        self.card_pods = MetricCard("Total Pods", "—", "")
        self.card_cpu_req = MetricCard("CPU Requests", "—", "")
        self.card_cpu_lim = MetricCard("CPU Limits", "—", "")
        self.card_mem_req = MetricCard("Memory Requests", "—", "")
        self.card_mem_lim = MetricCard("Memory Limits", "—", "")
        self.card_nodes = MetricCard("Nodes", "—", "")

        for card in [self.card_pods, self.card_cpu_req, self.card_cpu_lim,
                     self.card_mem_req, self.card_mem_lim, self.card_nodes]:
            card.setMinimumWidth(140)
            metrics_layout.addWidget(card)
        metrics_layout.addStretch()

        main_layout.addWidget(metrics_bar)

        # Main splitter: left=workload list, right=pod detail
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(4)
        main_layout.addWidget(splitter, 1)

        # Left panel: resource tabs
        left_panel = QWidget()
        left_panel.setMinimumWidth(340)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)

        # Resource type tabs (Pods / Deployments / Jobs / CronJobs / StatefulSets)
        self.res_tab_bar = QTabBar()
        for label in ["Pods", "Deployments", "Jobs", "CronJobs", "StatefulSets"]:
            self.res_tab_bar.addTab(label)
        self.res_tab_bar.setStyleSheet("""
            QTabBar::tab {
                background: #22252d; color: #9ea3b0;
                padding: 7px 14px; font-size: 12px;
                border-right: 1px solid #2d3139;
            }
            QTabBar::tab:selected { color: #2d6ae0; background: #1e2128; }
            QTabBar::tab:hover:!selected { color: #c0c4d0; }
        """)
        self.res_tab_bar.currentChanged.connect(self._on_resource_tab_changed)
        left_layout.addWidget(self.res_tab_bar)

        self.res_stack = QStackedWidget()

        # Pods table
        self.pods_table = self._build_pods_table()
        self.res_stack.addWidget(self.pods_table)

        # Deployments table
        self.deploy_table = self._build_workloads_table(
            ["Name", "Namespace", "Desired", "Available", "Status"]
        )
        self.res_stack.addWidget(self.deploy_table)

        # Jobs table
        self.jobs_table = self._build_workloads_table(
            ["Name", "Namespace", "Active", "Succeeded", "Failed", "Status"]
        )
        self.res_stack.addWidget(self.jobs_table)

        # CronJobs table
        self.cronjobs_table = self._build_workloads_table(
            ["Name", "Namespace", "Schedule", "Last Run", "Active", "Status"]
        )
        self.res_stack.addWidget(self.cronjobs_table)

        # StatefulSets table
        self.ssets_table = self._build_workloads_table(
            ["Name", "Namespace", "Desired", "Ready", "Status"]
        )
        self.res_stack.addWidget(self.ssets_table)

        left_layout.addWidget(self.res_stack, 1)
        splitter.addWidget(left_panel)

        # Right panel: detail
        self.detail_panel = PodDetailPanel(self.client)
        self.detail_panel.setMinimumWidth(400)
        splitter.addWidget(self.detail_panel)

        splitter.setSizes([420, 580])

    def _vline(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet("background-color: #2d3139; max-width: 1px;")
        return line

    def _build_pods_table(self) -> QTableWidget:
        t = QTableWidget(0, 8)
        t.setHorizontalHeaderLabels(
            ["Name", "Namespace", "Status", "Node", "Restarts", "CPU Req", "Mem Req", "Age"]
        )
        t.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        t.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        t.setShowGrid(False)
        t.verticalHeader().setDefaultSectionSize(34)
        t.itemSelectionChanged.connect(self._on_pod_selected)
        return t

    def _build_workloads_table(self, headers: List[str]) -> QTableWidget:
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        t.setShowGrid(False)
        t.verticalHeader().setDefaultSectionSize(34)
        return t

    def _on_namespace_changed(self, ns: str):
        self.refresh()

    def _on_resource_tab_changed(self, idx: int):
        self.res_stack.setCurrentIndex(idx)

    def _on_pod_selected(self):
        rows = self.pods_table.selectionModel().selectedRows()
        if not rows:
            return
        row = rows[0].row()
        # Retrieve stored pod from UserRole
        item = self.pods_table.item(row, 0)
        if item:
            pod = item.data(Qt.ItemDataRole.UserRole)
            if pod:
                self.detail_panel.display_pod(pod)

    def _toggle_auto_refresh(self, checked: bool):
        if checked:
            self.auto_refresh_btn.setText("Auto-Refresh: ON")
            self._refresh_timer.start(30000)
        else:
            self.auto_refresh_btn.setText("Auto-Refresh: OFF")
            self._refresh_timer.stop()

    def refresh(self):
        self.refresh_btn.setEnabled(False)
        self.refresh_btn.setText("Refreshing...")

        current_ns = self.ns_combo.currentText()
        namespaces = (
            self.client.namespaces
            if current_ns == "All Namespaces"
            else [current_ns]
        )

        # Summary worker
        summary_worker = ClusterWorker(self.client, "", "summary")
        summary_worker.summary_ready.connect(self._on_summary_ready)
        summary_worker.finished.connect(lambda: self._cleanup_worker(summary_worker))
        self._workers.append(summary_worker)
        summary_worker.start()

        # Workload workers per namespace
        self._all_pods: List[PodInfo] = []
        self._all_deployments: List[WorkloadInfo] = []
        self._all_jobs: List[WorkloadInfo] = []
        self._all_cronjobs: List[WorkloadInfo] = []
        self._all_ssets: List[WorkloadInfo] = []
        self._pending_ns = set(namespaces)

        for ns in namespaces:
            worker = ClusterWorker(self.client, ns, "workloads")
            worker.pods_ready.connect(self._on_pods_ready)
            worker.workloads_ready.connect(self._on_workloads_ready)
            worker.finished.connect(lambda w=worker, n=ns: self._on_ns_done(w, n))
            self._workers.append(worker)
            worker.start()

        # Also fetch pods
        for ns in namespaces:
            pod_worker = ClusterWorker(self.client, ns, "pods")
            pod_worker.pods_ready.connect(self._on_pods_ready)
            pod_worker.finished.connect(lambda w=pod_worker: self._cleanup_worker(w))
            self._workers.append(pod_worker)
            pod_worker.start()

    def _cleanup_worker(self, worker: QThread):
        if worker in self._workers:
            self._workers.remove(worker)
        if not self._workers:
            self.refresh_btn.setEnabled(True)
            self.refresh_btn.setText("Refresh Now")

    def _on_ns_done(self, worker: QThread, ns: str):
        self._pending_ns.discard(ns)
        self._cleanup_worker(worker)
        if not self._pending_ns:
            self._populate_tables()

    def _on_summary_ready(self, summary: ClusterSummary):
        self.conn_badge.set_connected(summary.connected, summary.error_message)
        self.card_pods.update_value(str(summary.pod_count))
        self.card_cpu_req.update_value(format_cpu(summary.total_cpu_requests))
        self.card_cpu_lim.update_value(format_cpu(summary.total_cpu_limits))
        self.card_mem_req.update_value(format_memory(summary.total_memory_requests_mi))
        self.card_mem_lim.update_value(format_memory(summary.total_memory_limits_mi))
        self.card_nodes.update_value(str(summary.node_count) if summary.node_count else "—")
        if summary.last_updated:
            self.last_updated_label.setText(f"Updated: {summary.last_updated}")

    def _on_pods_ready(self, namespace: str, pods: List[PodInfo]):
        existing_names = {p.name for p in self._all_pods}
        for p in pods:
            if p.name not in existing_names:
                self._all_pods.append(p)
                existing_names.add(p.name)
        self._populate_pods_table()

    def _on_workloads_ready(self, namespace: str, kind: str, workloads: List[WorkloadInfo]):
        if kind == "Deployment":
            self._all_deployments.extend(workloads)
        elif kind == "Job":
            self._all_jobs.extend(workloads)
        elif kind == "CronJob":
            self._all_cronjobs.extend(workloads)
        elif kind == "StatefulSet":
            self._all_ssets.extend(workloads)

    def _populate_tables(self):
        self._populate_deploy_table()
        self._populate_jobs_table()
        self._populate_cronjobs_table()
        self._populate_ssets_table()
        self.refresh_btn.setEnabled(True)
        self.refresh_btn.setText("Refresh Now")

    def _populate_pods_table(self):
        from datetime import datetime, timezone
        t = self.pods_table
        t.setUpdatesEnabled(False)
        t.setSortingEnabled(False)
        t.setRowCount(0)

        for pod in self._all_pods:
            row = t.rowCount()
            t.insertRow(row)

            name_item = QTableWidgetItem(pod.name)
            name_item.setData(Qt.ItemDataRole.UserRole, pod)
            t.setItem(row, 0, name_item)
            t.setItem(row, 1, QTableWidgetItem(pod.namespace))

            status_item = QTableWidgetItem(pod.status)
            color = get_status_color(pod.status)
            status_item.setForeground(QColor(color))
            t.setItem(row, 2, status_item)

            t.setItem(row, 3, QTableWidgetItem(pod.node))

            restart_item = QTableWidgetItem(str(pod.restart_count))
            if pod.restart_count > 0:
                restart_item.setForeground(QColor("#f39c12" if pod.restart_count < 5 else "#e74c3c"))
            t.setItem(row, 4, restart_item)

            t.setItem(row, 5, QTableWidgetItem(pod.metrics.cpu_request))
            t.setItem(row, 6, QTableWidgetItem(pod.metrics.memory_request))

            # Age
            age = "—"
            if pod.start_time:
                try:
                    from dateutil import parser as dtparser
                    start = dtparser.parse(str(pod.start_time))
                    if start.tzinfo is None:
                        start = start.replace(tzinfo=timezone.utc)
                    delta = datetime.now(timezone.utc) - start
                    days = delta.days
                    hours = delta.seconds // 3600
                    mins = (delta.seconds % 3600) // 60
                    if days > 0:
                        age = f"{days}d{hours}h"
                    elif hours > 0:
                        age = f"{hours}h{mins}m"
                    else:
                        age = f"{mins}m"
                except Exception:
                    age = str(pod.start_time)[:10]
            t.setItem(row, 7, QTableWidgetItem(age))

        t.setSortingEnabled(True)
        t.setUpdatesEnabled(True)
        t.resizeColumnToContents(1)
        t.resizeColumnToContents(2)
        t.resizeColumnToContents(4)

    def _populate_deploy_table(self):
        self._populate_generic_table(
            self.deploy_table,
            self._all_deployments,
            lambda wl, row, t: [
                QTableWidgetItem(wl.name),
                QTableWidgetItem(wl.namespace),
                QTableWidgetItem(str(wl.replicas)),
                QTableWidgetItem(str(wl.ready_replicas)),
                self._colored_status_item(wl.status),
            ]
        )

    def _populate_jobs_table(self):
        self._populate_generic_table(
            self.jobs_table,
            self._all_jobs,
            lambda wl, row, t: [
                QTableWidgetItem(wl.name),
                QTableWidgetItem(wl.namespace),
                QTableWidgetItem(str(wl.active_jobs)),
                QTableWidgetItem(str(wl.succeeded)),
                QTableWidgetItem(str(wl.failed)),
                self._colored_status_item(wl.status),
            ]
        )

    def _populate_cronjobs_table(self):
        self._populate_generic_table(
            self.cronjobs_table,
            self._all_cronjobs,
            lambda wl, row, t: [
                QTableWidgetItem(wl.name),
                QTableWidgetItem(wl.namespace),
                QTableWidgetItem(wl.schedule),
                QTableWidgetItem(wl.last_schedule),
                QTableWidgetItem(str(wl.active_jobs)),
                self._colored_status_item(wl.status),
            ]
        )

    def _populate_ssets_table(self):
        self._populate_generic_table(
            self.ssets_table,
            self._all_ssets,
            lambda wl, row, t: [
                QTableWidgetItem(wl.name),
                QTableWidgetItem(wl.namespace),
                QTableWidgetItem(str(wl.replicas)),
                QTableWidgetItem(str(wl.ready_replicas)),
                self._colored_status_item(wl.status),
            ]
        )

    def _populate_generic_table(self, table: QTableWidget, items: list, row_builder):
        table.setUpdatesEnabled(False)
        table.setSortingEnabled(False)
        table.setRowCount(0)
        for item in items:
            row = table.rowCount()
            table.insertRow(row)
            cells = row_builder(item, row, table)
            for col, cell in enumerate(cells):
                table.setItem(row, col, cell)
        table.setSortingEnabled(True)
        table.setUpdatesEnabled(True)

    def _colored_status_item(self, status: str) -> QTableWidgetItem:
        item = QTableWidgetItem(status)
        item.setForeground(QColor(get_status_color(status)))
        return item

    def start_auto_refresh(self, interval_ms: int = 30000):
        self._refresh_timer.start(interval_ms)

    def stop_auto_refresh(self):
        self._refresh_timer.stop()


class ClusterMonitorTab(QWidget):
    """Main cluster monitoring tab with sub-tabs per cluster."""

    def __init__(self, cluster_clients: List[SKEClusterClient], parent=None):
        super().__init__(parent)
        self.clients = cluster_clients
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        from PyQt6.QtWidgets import QTabWidget
        self.cluster_tabs = QTabWidget()
        self.cluster_tabs.setTabPosition(QTabWidget.TabPosition.West)
        self.cluster_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1a1d23;
            }
            QTabBar::tab {
                background-color: #1e2128;
                color: #9ea3b0;
                padding: 12px 16px;
                margin-bottom: 2px;
                border-right: 2px solid transparent;
                font-size: 13px;
                font-weight: 500;
                min-height: 20px;
                text-align: left;
            }
            QTabBar::tab:selected {
                background-color: #252830;
                color: #ffffff;
                border-right: 2px solid #2d6ae0;
                font-weight: 600;
            }
            QTabBar::tab:hover:!selected {
                background-color: #22252d;
                color: #c0c4d0;
            }
        """)

        self.panels: List[ClusterPanel] = []
        for client in self.clients:
            panel = ClusterPanel(client)
            self.cluster_tabs.addTab(panel, client.cluster_name)
            self.panels.append(panel)

        layout.addWidget(self.cluster_tabs)

    def connect_all(self):
        """Connect all clusters in background threads."""
        for i, (client, panel) in enumerate(zip(self.clients, self.panels)):
            def do_connect(c=client, p=panel):
                connected = c.connect()
                p.conn_badge.set_connected(connected, c.error_message if not connected else "")
                if connected:
                    p.refresh()
                    p.start_auto_refresh()

            t = threading.Thread(target=do_connect, daemon=True)
            t.start()

    def refresh_all(self):
        for panel in self.panels:
            panel.refresh()
