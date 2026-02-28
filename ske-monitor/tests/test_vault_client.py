"""Unit tests for Vault client."""

import pytest
from unittest.mock import patch, MagicMock
from src.core.vault_client import VaultClient


VAULT_CONFIG = {
    "endpoint": "https://vault-dev.sc.net:8200",
    "auth_path": "/v1/ccib/auth/approle/login",
    "role_id": "test-role-id",
    "secret_id": "test-secret-id",
    "verify_ssl": False,
    "timeout": 10,
    "db_credentials": [
        {
            "id": "cc_tmx_usr",
            "display_name": "CC TMX User",
            "path": "scb/dc26066n_1268245676/pdbd_dc26066n_rw",
            "description": "Test DB",
        }
    ],
}


class TestVaultClient:
    def test_init(self):
        vc = VaultClient(VAULT_CONFIG)
        assert vc.endpoint == "https://vault-dev.sc.net:8200"
        assert vc.role_id == "test-role-id"

    def test_resolve_env(self):
        import os
        os.environ["TEST_VAR"] = "test_value"
        result = VaultClient._resolve_env("${TEST_VAR}")
        assert result == "test_value"
        os.environ.pop("TEST_VAR")

    def test_resolve_env_missing(self):
        result = VaultClient._resolve_env("${NON_EXISTENT_VAR_12345}")
        assert result == "${NON_EXISTENT_VAR_12345}"

    def test_resolve_env_plain(self):
        result = VaultClient._resolve_env("plain_value")
        assert result == "plain_value"

    @patch("requests.Session.post")
    def test_authenticate_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()
        mock_resp.json.return_value = {
            "auth": {
                "client_token": "test-token-abc123",
                "lease_duration": 3600,
            }
        }
        mock_post.return_value = mock_resp

        vc = VaultClient(VAULT_CONFIG)
        result = vc.authenticate()
        assert result is True
        assert vc._client_token == "test-token-abc123"

    @patch("requests.Session.post")
    def test_authenticate_failure(self, mock_post):
        import requests
        mock_resp = MagicMock()
        mock_resp.status_code = 403
        mock_resp.text = "permission denied"
        mock_post.side_effect = requests.HTTPError(response=mock_resp)

        vc = VaultClient(VAULT_CONFIG)
        result = vc.authenticate()
        assert result is False
