"""
HashiCorp Vault Client for SKE Monitor.
Handles authentication, credential retrieval, and password rotation.
"""

import os
import time
import logging
import threading
from typing import Optional, Dict, List, Any
from dataclasses import dataclass

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logger = logging.getLogger(__name__)


@dataclass
class DBCredential:
    cred_id: str
    display_name: str
    description: str
    path: str
    host: str = ""
    service: str = ""
    port: str = ""
    username: str = ""
    password: str = ""
    last_rotation: str = ""
    rotation_period: int = 0
    ttl: int = 0
    lease_id: str = ""
    error: str = ""
    loaded: bool = False


class VaultClient:
    """HashiCorp Vault API client using AppRole authentication."""

    TOKEN_REFRESH_BUFFER = 300  # refresh 5 min before expiry

    def __init__(self, vault_config: Dict):
        self.endpoint = vault_config.get("endpoint", "https://vault-dev.sc.net:8200").rstrip("/")
        self.auth_path = vault_config.get("auth_path", "/v1/ccib/auth/approle/login")
        self.role_id = self._resolve_env(vault_config.get("role_id", ""))
        self.secret_id = self._resolve_env(vault_config.get("secret_id", ""))
        self.verify_ssl = vault_config.get("verify_ssl", False)
        self.timeout = vault_config.get("timeout", 30)
        self.db_configs = vault_config.get("db_credentials", [])

        self._client_token: Optional[str] = None
        self._token_expiry: float = 0
        self._lock = threading.Lock()
        self._session = requests.Session()
        self._session.verify = self.verify_ssl

        # Parse DB connection info from URLs in config
        self._db_connection_map = self._build_db_connection_map(vault_config)

    @staticmethod
    def _resolve_env(value: str) -> str:
        if value.startswith("${") and value.endswith("}"):
            env_key = value[2:-1]
            return os.environ.get(env_key, "")
        return value

    def _build_db_connection_map(self, vault_config: Dict) -> Dict[str, Dict]:
        """
        Build a map of credential ID to DB connection info.
        In production these would come from Vault's dynamic secrets or a config.
        The URLs seen in VaultConfig.HEIC contain host/service/port info.
        """
        # Extracted from VaultConfig.HEIC - the static-creds paths include host info
        return {
            "cc_tmx_usr": {
                "host": "pdbd.dc26066n.rw.standardchartered.com",
                "service": "dc26066n",
                "port": "1521",
            },
            "cc_tmx_usr2": {
                "host": "pdbd.dc26066n1.rw.standardchartered.com",
                "service": "dc26066n1",
                "port": "1521",
            },
        }

    def authenticate(self) -> bool:
        """Authenticate to Vault using AppRole and get a client token."""
        with self._lock:
            try:
                url = f"{self.endpoint}{self.auth_path}"
                payload = {
                    "role_id": self.role_id,
                    "secret_id": self.secret_id,
                }
                resp = self._session.post(url, json=payload, timeout=self.timeout)
                resp.raise_for_status()
                data = resp.json()

                auth = data.get("auth", {})
                self._client_token = auth.get("client_token", "")
                lease_duration = auth.get("lease_duration", 3600)
                self._token_expiry = time.time() + lease_duration

                if self._client_token:
                    logger.info("Vault authentication successful")
                    return True

                logger.error(f"Vault auth response missing token: {data}")
                return False

            except requests.HTTPError as e:
                logger.error(f"Vault auth HTTP error: {e.response.status_code} - {e.response.text}")
                return False
            except Exception as e:
                logger.error(f"Vault auth error: {e}")
                return False

    def _ensure_authenticated(self) -> bool:
        if not self._client_token:
            return self.authenticate()
        if time.time() > self._token_expiry - self.TOKEN_REFRESH_BUFFER:
            return self.authenticate()
        return True

    def _get_headers(self) -> Dict[str, str]:
        return {
            "X-Vault-Token": self._client_token or "",
            "Content-Type": "application/json",
        }

    def get_credential(self, cred_config: Dict) -> DBCredential:
        """Fetch a database credential from Vault."""
        cred_id = cred_config.get("id", "")
        display_name = cred_config.get("display_name", cred_id)
        description = cred_config.get("description", "")
        path = cred_config.get("path", "")

        conn_info = self._db_connection_map.get(cred_id, {})
        cred = DBCredential(
            cred_id=cred_id,
            display_name=display_name,
            description=description,
            path=path,
            host=conn_info.get("host", ""),
            service=conn_info.get("service", ""),
            port=conn_info.get("port", ""),
        )

        if not self._ensure_authenticated():
            cred.error = "Vault authentication failed"
            return cred

        try:
            # Vault API v1 - get secret
            url = f"{self.endpoint}/v1/{path}"
            resp = self._session.get(url, headers=self._get_headers(), timeout=self.timeout)

            if resp.status_code == 200:
                data = resp.json()
                secret_data = data.get("data", {})

                cred.username = secret_data.get("username", "")
                cred.password = secret_data.get("password", "")
                cred.last_rotation = secret_data.get("last_vault_rotation", "")
                cred.rotation_period = secret_data.get("rotation_period", 0)
                cred.ttl = secret_data.get("ttl", 0)
                cred.lease_id = data.get("lease_id", "")
                cred.loaded = True

                # Enrich host/service/port if returned by Vault
                if "host" in secret_data:
                    cred.host = secret_data["host"]
                if "port" in secret_data:
                    cred.port = str(secret_data["port"])
                if "service" in secret_data:
                    cred.service = secret_data["service"]

            elif resp.status_code == 403:
                cred.error = "Access denied - check Vault policies"
            elif resp.status_code == 404:
                cred.error = f"Secret path not found: {path}"
            else:
                cred.error = f"Vault returned HTTP {resp.status_code}: {resp.text[:200]}"

        except requests.ConnectionError as e:
            cred.error = f"Cannot connect to Vault: {e}"
        except Exception as e:
            cred.error = f"Error fetching credential: {e}"

        return cred

    def get_all_credentials(self) -> List[DBCredential]:
        """Fetch all configured DB credentials from Vault."""
        credentials = []
        for cred_config in self.db_configs:
            cred = self.get_credential(cred_config)
            credentials.append(cred)
        return credentials

    def rotate_password(self, cred_id: str, path: str) -> Dict[str, Any]:
        """Rotate a database password in Vault."""
        if not self._ensure_authenticated():
            return {"success": False, "error": "Vault authentication failed"}

        try:
            # Vault rotate endpoint for static credentials
            rotate_url = f"{self.endpoint}/v1/{path}/rotate"
            resp = self._session.post(
                rotate_url,
                headers=self._get_headers(),
                timeout=self.timeout,
            )

            if resp.status_code in (200, 204):
                logger.info(f"Password rotated for {cred_id}")
                return {"success": True, "message": "Password rotated successfully"}
            elif resp.status_code == 404:
                # Try alternate rotate path
                alt_url = f"{self.endpoint}/v1/database/rotate-role/{cred_id}"
                resp2 = self._session.post(
                    alt_url,
                    headers=self._get_headers(),
                    timeout=self.timeout,
                )
                if resp2.status_code in (200, 204):
                    return {"success": True, "message": "Password rotated successfully"}
                return {"success": False, "error": f"Rotate endpoint not found (404)"}
            else:
                return {
                    "success": False,
                    "error": f"Vault returned HTTP {resp.status_code}: {resp.text[:200]}",
                }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def check_connectivity(self) -> Dict[str, Any]:
        """Check if Vault is reachable."""
        try:
            resp = self._session.get(
                f"{self.endpoint}/v1/sys/health",
                timeout=5,
            )
            data = resp.json()
            return {
                "reachable": True,
                "initialized": data.get("initialized", False),
                "sealed": data.get("sealed", False),
                "version": data.get("version", "unknown"),
            }
        except Exception as e:
            return {"reachable": False, "error": str(e)}
