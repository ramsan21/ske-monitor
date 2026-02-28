"""
Kubernetes API Client for SKE Cluster Monitoring.
High-performance async client with caching and connection pooling.
"""

import os
import time
import logging
import threading
from typing import Optional, Dict, List, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone

import requests
import urllib3
from kubernetes import client, config
from kubernetes.client.rest import ApiException

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logger = logging.getLogger(__name__)


@dataclass
class ResourceMetrics:
    cpu_request: str = "0"
    cpu_limit: str = "0"
    cpu_usage: str = "0"
    memory_request: str = "0"
    memory_limit: str = "0"
    memory_usage: str = "0"


@dataclass
class PodInfo:
    name: str
    namespace: str
    status: str
    phase: str
    node: str
    restart_count: int
    ready: bool
    containers: List[Dict]
    conditions: List[Dict]
    events: List[Dict]
    metrics: ResourceMetrics
    start_time: Optional[str]
    labels: Dict
    annotations: Dict
    current_logs: str = ""
    previous_logs: str = ""
    restart_reason: str = ""
    ip: str = ""


@dataclass
class WorkloadInfo:
    name: str
    namespace: str
    kind: str
    replicas: int = 0
    ready_replicas: int = 0
    status: str = ""
    labels: Dict = field(default_factory=dict)
    schedule: str = ""
    last_schedule: str = ""
    active_jobs: int = 0
    succeeded: int = 0
    failed: int = 0
    start_time: str = ""
    completion_time: str = ""


@dataclass
class ClusterSummary:
    cluster_id: str
    cluster_name: str
    connected: bool
    total_cpu_requests: float = 0.0
    total_cpu_limits: float = 0.0
    total_memory_requests_mi: float = 0.0
    total_memory_limits_mi: float = 0.0
    node_count: int = 0
    pod_count: int = 0
    namespace_count: int = 0
    error_message: str = ""
    last_updated: str = ""


def parse_cpu(cpu_str: str) -> float:
    """Convert CPU string (100m, 1, 0.5) to millicores float."""
    if not cpu_str or cpu_str == "0":
        return 0.0
    cpu_str = str(cpu_str).strip()
    if cpu_str.endswith("m"):
        return float(cpu_str[:-1])
    try:
        return float(cpu_str) * 1000
    except (ValueError, TypeError):
        return 0.0


def parse_memory(mem_str: str) -> float:
    """Convert memory string to MiB float."""
    if not mem_str or mem_str == "0":
        return 0.0
    mem_str = str(mem_str).strip()
    units = {
        "Ki": 1 / 1024, "Mi": 1.0, "Gi": 1024.0,
        "Ti": 1024 * 1024.0, "K": 1 / 1024,
        "M": 1.0, "G": 1024.0, "T": 1024 * 1024.0,
    }
    for unit, factor in units.items():
        if mem_str.endswith(unit):
            try:
                return float(mem_str[: -len(unit)]) * factor
            except (ValueError, TypeError):
                return 0.0
    try:
        return float(mem_str) / (1024 * 1024)
    except (ValueError, TypeError):
        return 0.0


def format_cpu(millicores: float) -> str:
    if millicores >= 1000:
        return f"{millicores / 1000:.2f} cores"
    return f"{millicores:.0f}m"


def format_memory(mib: float) -> str:
    if mib >= 1024:
        return f"{mib / 1024:.2f} GiB"
    return f"{mib:.0f} MiB"


class SKEClusterClient:
    """High-performance Kubernetes client for a single SKE cluster."""

    CACHE_TTL = 20  # seconds

    def __init__(self, cluster_config: Dict):
        self.config = cluster_config
        self.cluster_id = cluster_config["id"]
        self.cluster_name = cluster_config["name"]
        self.api_url = cluster_config["api_url"]
        self.auth_url = cluster_config["auth_url"]
        self.username = cluster_config["username"]
        self.password = self._resolve_env(cluster_config.get("password", ""))
        self.namespaces = cluster_config.get("namespaces", [])
        self.verify_ssl = cluster_config.get("verify_ssl", False)

        self._token: Optional[str] = None
        self._token_expiry: float = 0
        self._k8s_client: Optional[client.ApiClient] = None
        self._lock = threading.Lock()
        self._cache: Dict[str, Any] = {}
        self._cache_times: Dict[str, float] = {}
        self.connected = False
        self.error_message = ""

    @staticmethod
    def _resolve_env(value: str) -> str:
        if value.startswith("${") and value.endswith("}"):
            env_key = value[2:-1]
            return os.environ.get(env_key, "")
        return value

    def _get_cached(self, key: str) -> Optional[Any]:
        now = time.time()
        if key in self._cache and (now - self._cache_times.get(key, 0)) < self.CACHE_TTL:
            return self._cache[key]
        return None

    def _set_cache(self, key: str, value: Any):
        self._cache[key] = value
        self._cache_times[key] = time.time()

    def _authenticate(self) -> bool:
        """Authenticate against SKE auth endpoint."""
        try:
            session = requests.Session()
            session.verify = self.verify_ssl
            # Try token-based auth (OpenShift/OKD style)
            auth_endpoint = f"{self.auth_url}/oauth/authorize"
            params = {
                "response_type": "token",
                "client_id": "openshift-challenging-client",
            }
            resp = session.get(
                auth_endpoint,
                params=params,
                auth=(self.username, self.password),
                allow_redirects=True,
                timeout=15,
            )
            # Extract token from Location header or URL fragment
            token = None
            for r in [resp] + list(resp.history):
                loc = r.headers.get("Location", "")
                if "access_token=" in loc:
                    token = loc.split("access_token=")[1].split("&")[0]
                    break
            if not token and resp.url and "access_token=" in resp.url:
                token = resp.url.split("access_token=")[1].split("&")[0]

            if token:
                self._token = token
                self._token_expiry = time.time() + 3600
                logger.info(f"Authenticated to {self.cluster_name}")
                return True

            # Fallback: basic token from response body
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    if "token" in data:
                        self._token = data["token"]
                        self._token_expiry = time.time() + 3600
                        return True
                except Exception:
                    pass

            logger.warning(f"Auth to {self.cluster_name} returned {resp.status_code}")
            return False
        except Exception as e:
            logger.error(f"Auth error for {self.cluster_name}: {e}")
            self.error_message = str(e)
            return False

    def _build_k8s_client(self) -> bool:
        """Build kubernetes API client using token."""
        try:
            configuration = client.Configuration()
            configuration.host = self.api_url
            configuration.verify_ssl = self.verify_ssl
            if self._token:
                configuration.api_key = {"authorization": f"Bearer {self._token}"}
                configuration.api_key_prefix = {"authorization": ""}
                # Actually just set Bearer token directly
                configuration.api_key = {"BearerToken": self._token}
                configuration.api_key_prefix = {"BearerToken": "Bearer"}

            self._k8s_client = client.ApiClient(configuration)
            self.connected = True
            return True
        except Exception as e:
            logger.error(f"Failed to build k8s client for {self.cluster_name}: {e}")
            self.error_message = str(e)
            return False

    def connect(self) -> bool:
        """Connect to cluster - authenticate and build client."""
        with self._lock:
            # If password is set, try token auth; otherwise try in-cluster or kubeconfig
            if self.password:
                if not self._authenticate():
                    # Try direct Bearer token approach
                    pass
            try:
                # Build client even without token for environments with kubeconfig
                configuration = client.Configuration()
                configuration.host = self.api_url
                configuration.verify_ssl = self.verify_ssl
                if self._token:
                    configuration.api_key = {"BearerToken": self._token}
                    configuration.api_key_prefix = {"BearerToken": "Bearer"}

                self._k8s_client = client.ApiClient(configuration)
                # Test connectivity
                v1 = client.CoreV1Api(self._k8s_client)
                v1.list_namespace(_request_timeout=10)
                self.connected = True
                self.error_message = ""
                logger.info(f"Connected to {self.cluster_name}")
                return True
            except Exception as e:
                self.error_message = str(e)
                self.connected = False
                logger.error(f"Connection failed for {self.cluster_name}: {e}")
                return False

    def _ensure_connected(self) -> bool:
        if not self.connected or self._k8s_client is None:
            return self.connect()
        if self._token and time.time() > self._token_expiry - 300:
            return self.connect()
        return True

    def get_cluster_summary(self) -> ClusterSummary:
        cache_key = "cluster_summary"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        summary = ClusterSummary(
            cluster_id=self.cluster_id,
            cluster_name=self.cluster_name,
            connected=self.connected,
            error_message=self.error_message,
        )

        if not self._ensure_connected():
            summary.connected = False
            summary.error_message = self.error_message
            return summary

        try:
            v1 = client.CoreV1Api(self._k8s_client)
            namespaces = v1.list_namespace(_request_timeout=10)
            summary.namespace_count = len(namespaces.items)

            # Count pods across all monitored namespaces
            total_cpu_req = 0.0
            total_cpu_lim = 0.0
            total_mem_req = 0.0
            total_mem_lim = 0.0
            total_pods = 0

            for ns in self.namespaces:
                try:
                    pods = v1.list_namespaced_pod(ns, _request_timeout=10)
                    total_pods += len(pods.items)
                    for pod in pods.items:
                        for container in (pod.spec.containers or []):
                            if container.resources:
                                req = container.resources.requests or {}
                                lim = container.resources.limits or {}
                                total_cpu_req += parse_cpu(req.get("cpu", "0"))
                                total_cpu_lim += parse_cpu(lim.get("cpu", "0"))
                                total_mem_req += parse_memory(req.get("memory", "0"))
                                total_mem_lim += parse_memory(lim.get("memory", "0"))
                except ApiException:
                    pass

            summary.total_cpu_requests = total_cpu_req
            summary.total_cpu_limits = total_cpu_lim
            summary.total_memory_requests_mi = total_mem_req
            summary.total_memory_limits_mi = total_mem_lim
            summary.pod_count = total_pods
            summary.connected = True
            summary.last_updated = datetime.now(timezone.utc).strftime("%H:%M:%S")

            # Try to get node count
            try:
                nodes = v1.list_node(_request_timeout=10)
                summary.node_count = len(nodes.items)
            except Exception:
                pass

        except Exception as e:
            summary.connected = False
            summary.error_message = str(e)

        self._set_cache(cache_key, summary)
        return summary

    def get_pods(self, namespace: str) -> List[PodInfo]:
        cache_key = f"pods_{namespace}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        if not self._ensure_connected():
            return []

        pods_info = []
        try:
            v1 = client.CoreV1Api(self._k8s_client)
            pods = v1.list_namespaced_pod(namespace, _request_timeout=15)

            for pod in pods.items:
                restart_count = 0
                container_info = []
                restart_reason = ""

                for cs in (pod.status.container_statuses or []):
                    restart_count += cs.restart_count or 0
                    state_info = {}
                    if cs.state:
                        if cs.state.running:
                            state_info["state"] = "Running"
                            state_info["started_at"] = str(cs.state.running.started_at or "")
                        elif cs.state.waiting:
                            state_info["state"] = "Waiting"
                            state_info["reason"] = cs.state.waiting.reason or ""
                            state_info["message"] = cs.state.waiting.message or ""
                            if cs.state.waiting.reason:
                                restart_reason = cs.state.waiting.reason
                        elif cs.state.terminated:
                            state_info["state"] = "Terminated"
                            state_info["reason"] = cs.state.terminated.reason or ""
                            state_info["exit_code"] = cs.state.terminated.exit_code

                    last_state = {}
                    if cs.last_state and cs.last_state.terminated:
                        lt = cs.last_state.terminated
                        last_state = {
                            "reason": lt.reason or "",
                            "exit_code": lt.exit_code,
                            "finished_at": str(lt.finished_at or ""),
                        }
                        if not restart_reason and lt.reason:
                            restart_reason = lt.reason

                    container_info.append({
                        "name": cs.name,
                        "ready": cs.ready,
                        "restart_count": cs.restart_count or 0,
                        "image": cs.image or "",
                        "state": state_info,
                        "last_state": last_state,
                    })

                conditions = []
                for cond in (pod.status.conditions or []):
                    conditions.append({
                        "type": cond.type,
                        "status": cond.status,
                        "reason": cond.reason or "",
                        "message": cond.message or "",
                    })

                phase = pod.status.phase or "Unknown"
                ready = all(c.ready for c in (pod.status.container_statuses or []) if c.ready is not None)

                # Resource metrics from spec
                total_cpu_req = 0.0
                total_mem_req = 0.0
                for container in (pod.spec.containers or []):
                    if container.resources and container.resources.requests:
                        total_cpu_req += parse_cpu(container.resources.requests.get("cpu", "0"))
                        total_mem_req += parse_memory(container.resources.requests.get("memory", "0"))

                metrics = ResourceMetrics(
                    cpu_request=format_cpu(total_cpu_req),
                    memory_request=format_memory(total_mem_req),
                )

                pod_info = PodInfo(
                    name=pod.metadata.name,
                    namespace=namespace,
                    status=phase,
                    phase=phase,
                    node=pod.spec.node_name or "Unscheduled",
                    restart_count=restart_count,
                    ready=ready,
                    containers=container_info,
                    conditions=conditions,
                    events=[],
                    metrics=metrics,
                    start_time=str(pod.status.start_time) if pod.status.start_time else "",
                    labels=pod.metadata.labels or {},
                    annotations={},
                    restart_reason=restart_reason,
                    ip=pod.status.pod_ip or "",
                )
                pods_info.append(pod_info)

        except ApiException as e:
            logger.error(f"K8s API error getting pods in {namespace}: {e}")
        except Exception as e:
            logger.error(f"Error getting pods in {namespace}: {e}")

        self._set_cache(cache_key, pods_info)
        return pods_info

    def get_pod_logs(self, namespace: str, pod_name: str, previous: bool = False, lines: int = 200) -> str:
        try:
            if not self._ensure_connected():
                return "Not connected to cluster"
            v1 = client.CoreV1Api(self._k8s_client)
            logs = v1.read_namespaced_pod_log(
                pod_name, namespace,
                previous=previous,
                tail_lines=lines,
                _request_timeout=20,
            )
            return logs or "(No logs available)"
        except ApiException as e:
            if e.status == 400 and previous:
                return "(No previous logs - pod has not been restarted)"
            return f"Error fetching logs: {e.reason} (status {e.status})"
        except Exception as e:
            return f"Error: {e}"

    def get_pod_events(self, namespace: str, pod_name: str) -> List[Dict]:
        cache_key = f"events_{namespace}_{pod_name}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        events = []
        try:
            if not self._ensure_connected():
                return events
            v1 = client.CoreV1Api(self._k8s_client)
            field_selector = f"involvedObject.name={pod_name},involvedObject.namespace={namespace}"
            ev_list = v1.list_namespaced_event(namespace, field_selector=field_selector, _request_timeout=10)
            for ev in ev_list.items:
                events.append({
                    "type": ev.type or "",
                    "reason": ev.reason or "",
                    "message": ev.message or "",
                    "count": ev.count or 0,
                    "first_time": str(ev.first_timestamp) if ev.first_timestamp else "",
                    "last_time": str(ev.last_timestamp) if ev.last_timestamp else "",
                    "source": ev.source.component if ev.source else "",
                })
        except Exception as e:
            logger.error(f"Error getting events for {pod_name}: {e}")

        self._set_cache(cache_key, events)
        return events

    def get_deployments(self, namespace: str) -> List[WorkloadInfo]:
        cache_key = f"deployments_{namespace}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        workloads = []
        try:
            if not self._ensure_connected():
                return workloads
            apps_v1 = client.AppsV1Api(self._k8s_client)
            deps = apps_v1.list_namespaced_deployment(namespace, _request_timeout=10)
            for dep in deps.items:
                spec = dep.spec or {}
                status = dep.status or {}
                available = status.available_replicas or 0
                desired = spec.replicas or 0
                wl = WorkloadInfo(
                    name=dep.metadata.name,
                    namespace=namespace,
                    kind="Deployment",
                    replicas=desired,
                    ready_replicas=available,
                    status="Available" if available == desired else "Degraded",
                    labels=dep.metadata.labels or {},
                )
                workloads.append(wl)
        except Exception as e:
            logger.error(f"Error getting deployments in {namespace}: {e}")

        self._set_cache(cache_key, workloads)
        return workloads

    def get_jobs(self, namespace: str) -> List[WorkloadInfo]:
        cache_key = f"jobs_{namespace}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        workloads = []
        try:
            if not self._ensure_connected():
                return workloads
            batch_v1 = client.BatchV1Api(self._k8s_client)
            jobs = batch_v1.list_namespaced_job(namespace, _request_timeout=10)
            for job in jobs.items:
                status = job.status or {}
                succeeded = status.succeeded or 0
                failed = status.failed or 0
                active = status.active or 0
                wl_status = "Succeeded" if succeeded > 0 and active == 0 else (
                    "Failed" if failed > 0 else "Running" if active > 0 else "Pending"
                )
                wl = WorkloadInfo(
                    name=job.metadata.name,
                    namespace=namespace,
                    kind="Job",
                    succeeded=succeeded,
                    failed=failed,
                    active_jobs=active,
                    status=wl_status,
                    start_time=str(status.start_time) if status.start_time else "",
                    completion_time=str(status.completion_time) if status.completion_time else "",
                )
                workloads.append(wl)
        except Exception as e:
            logger.error(f"Error getting jobs in {namespace}: {e}")

        self._set_cache(cache_key, workloads)
        return workloads

    def get_cronjobs(self, namespace: str) -> List[WorkloadInfo]:
        cache_key = f"cronjobs_{namespace}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        workloads = []
        try:
            if not self._ensure_connected():
                return workloads
            batch_v1 = client.BatchV1Api(self._k8s_client)
            cronjobs = batch_v1.list_namespaced_cron_job(namespace, _request_timeout=10)
            for cj in cronjobs.items:
                status = cj.status or {}
                spec = cj.spec or {}
                last_sched = str(status.last_schedule_time) if status.last_schedule_time else "Never"
                active = len(status.active) if status.active else 0
                wl = WorkloadInfo(
                    name=cj.metadata.name,
                    namespace=namespace,
                    kind="CronJob",
                    schedule=spec.schedule or "",
                    last_schedule=last_sched,
                    active_jobs=active,
                    status="Active" if active > 0 else "Idle",
                )
                workloads.append(wl)
        except Exception as e:
            logger.error(f"Error getting cronjobs in {namespace}: {e}")

        self._set_cache(cache_key, workloads)
        return workloads

    def get_statefulsets(self, namespace: str) -> List[WorkloadInfo]:
        cache_key = f"statefulsets_{namespace}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached

        workloads = []
        try:
            if not self._ensure_connected():
                return workloads
            apps_v1 = client.AppsV1Api(self._k8s_client)
            ssets = apps_v1.list_namespaced_stateful_set(namespace, _request_timeout=10)
            for ss in ssets.items:
                spec = ss.spec or {}
                status = ss.status or {}
                ready = status.ready_replicas or 0
                desired = spec.replicas or 0
                wl = WorkloadInfo(
                    name=ss.metadata.name,
                    namespace=namespace,
                    kind="StatefulSet",
                    replicas=desired,
                    ready_replicas=ready,
                    status="Ready" if ready == desired else "Degraded",
                    labels=ss.metadata.labels or {},
                )
                workloads.append(wl)
        except Exception as e:
            logger.error(f"Error getting statefulsets in {namespace}: {e}")

        self._set_cache(cache_key, workloads)
        return workloads

    def invalidate_cache(self):
        self._cache.clear()
        self._cache_times.clear()
