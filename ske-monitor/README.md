# SKE Monitor

High-performance Python UI tool for monitoring SKE (Standard Chartered Kubernetes Environment) clusters and managing HashiCorp Vault database credentials.

## Features

### Cluster Monitoring Tab
- **Resource Summary**: Total CPU requests/limits, memory requests/limits, pod count per cluster
- **Multi-cluster support**: Cluster 1 (sket011) and Cluster 2 (sket415)
- **Multi-namespace**: All configured namespaces selectable via dropdown
- **Workload views**: Pods, Deployments, Jobs, CronJobs, StatefulSets
- **Pod detail panel**:
  - Status, node, IP, start time, restart count and reason
  - CPU and memory resource requests
  - Current and previous container logs (200 lines)
  - Kubernetes events with type/reason/count
  - Container state, readiness, and last-state info
  - Pod conditions and labels
- **Auto-refresh**: 30-second interval (toggle on/off)
- **Sortable tables** with color-coded statuses

### Vault Secrets Tab
- **AppRole authentication** to HashiCorp Vault
- **Credential cards** showing: Host, Service/SID, Port, User ID
- **Password management**: Hidden by default, one-click copy only
- **Password rotation**: With confirmation dialog and auto-reload
- **Per-credential reload** without refreshing all
- **Rotation metadata**: Last rotation time, rotation period, TTL

## Quick Start

### Prerequisites
- Python 3.9+
- Network access to SKE clusters and Vault

### Installation

**Windows:**
```bat
scripts\install.bat
```

**Linux/Mac:**
```bash
bash scripts/install.sh
```

### Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your credentials:
   ```env
   CLUSTER_1_PASSWORD=your_cluster1_password
   CLUSTER_2_PASSWORD=your_cluster2_password
   VAULT_ROLE_ID=your_vault_role_id
   VAULT_SECRET_ID=your_vault_secret_id
   ```

3. Edit `config/clusters.yaml` and `config/vault.yaml` if endpoints differ.

### Running

**Windows:**
```bat
scripts\run.bat
```

**Linux/Mac:**
```bash
source .venv/bin/activate
python main.py
```

**Debug mode:**
```bash
python main.py --debug
```

## Project Structure

```
ske-monitor/
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Python-only Docker image
├── azure-pipelines.yml        # ADO CI/CD pipeline
├── .env.example               # Environment variable template
├── config/
│   ├── clusters.yaml          # SKE cluster configuration
│   └── vault.yaml             # Vault configuration
├── src/
│   ├── core/
│   │   ├── k8s_client.py      # Kubernetes API client
│   │   ├── vault_client.py    # Vault API client
│   │   └── config_loader.py   # Configuration loader
│   └── ui/
│       ├── main_window.py     # Main application window
│       ├── cluster_tab.py     # Cluster monitoring tab
│       ├── vault_tab.py       # Vault secrets tab
│       ├── widgets.py         # Reusable UI components
│       ├── styles.py          # Dark theme stylesheet
│       └── settings_dialog.py # Settings dialog
├── k8s/
│   ├── deployment.yaml        # K8s deployment manifest
│   └── secrets.yaml           # K8s secrets template
├── pipeline-templates/
│   └── deploy-steps.yml       # Reusable ADO deploy steps
├── scripts/
│   ├── install.sh             # Linux/Mac installer
│   ├── install.bat            # Windows installer
│   └── run.bat                # Windows run script
└── tests/
    ├── test_k8s_client.py     # K8s client unit tests
    └── test_vault_client.py   # Vault client unit tests
```

## CI/CD Pipeline (ADO)

The `azure-pipelines.yml` defines:

| Stage | Trigger | Action |
|-------|---------|--------|
| Validate | All pushes | Lint + unit tests |
| Build | After validate | Build & push Docker image to Artifactory |
| DeployToSIT | `develop` branch | Deploy to sket415 |
| DeployToUAT | After SIT | Deploy to sket011 |
| DeployToPROD | `main` branch + UAT | Deploy to production |

### Required ADO Variables/Secrets
- `SKE_SERVICE_ACCOUNT` - Service account username
- `SKE_SERVICE_PASSWORD` - Service account password
- Artifactory service connection: `Artifactory-SCB`

## Docker

Build locally:
```bash
docker build -t ske-monitor .
```

Run with credentials:
```bash
docker run -e CLUSTER_1_PASSWORD=xxx \
           -e CLUSTER_2_PASSWORD=xxx \
           -e VAULT_ROLE_ID=xxx \
           -e VAULT_SECRET_ID=xxx \
           ske-monitor
```

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `F5` | Refresh all |
| `Ctrl+,` | Open settings |
| `Ctrl+Q` | Quit |

## Performance Notes

- All cluster API calls run in background `QThread` workers
- Response caching (20s TTL) prevents redundant API calls
- Tables use `setUpdatesEnabled(False)` during batch updates
- Connection pooling via `requests.Session`
- Parallel namespace fetching for multi-namespace clusters

## Security Notes

- Passwords are **never** displayed in the UI - copy-only
- Credentials are loaded from environment variables only
- `.env` file is gitignored
- SSL verification can be configured per-cluster
- Vault tokens are refreshed automatically before expiry
