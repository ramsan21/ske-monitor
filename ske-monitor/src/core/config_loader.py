"""
Configuration loader for SKE Monitor.
Loads cluster and vault configurations from YAML files with env var substitution.
"""

import os
import re
import logging
from typing import Dict, Any
from pathlib import Path

import yaml
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


def _resolve_env_vars(obj: Any) -> Any:
    """Recursively resolve ${ENV_VAR} placeholders in config values."""
    if isinstance(obj, str):
        pattern = re.compile(r"\$\{([^}]+)\}")
        def replacer(match):
            env_key = match.group(1)
            return os.environ.get(env_key, match.group(0))
        return pattern.sub(replacer, obj)
    elif isinstance(obj, dict):
        return {k: _resolve_env_vars(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_env_vars(item) for item in obj]
    return obj


def load_config(config_dir: str = None) -> Dict[str, Any]:
    """
    Load all configuration files and return combined config dict.
    Loads .env file if present.
    """
    if config_dir is None:
        # Find config directory relative to this file
        base = Path(__file__).parent.parent.parent
        config_dir = base / "config"
    else:
        config_dir = Path(config_dir)

    # Load .env file
    env_file = config_dir.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
        logger.info(f"Loaded .env from {env_file}")
    else:
        # Try .env in current working directory
        cwd_env = Path.cwd() / ".env"
        if cwd_env.exists():
            load_dotenv(cwd_env)

    config = {}

    # Load clusters config
    clusters_file = config_dir / "clusters.yaml"
    if clusters_file.exists():
        with open(clusters_file, "r") as f:
            clusters_raw = yaml.safe_load(f)
        config["clusters"] = _resolve_env_vars(clusters_raw)
        logger.info(f"Loaded clusters config: {len(config['clusters'].get('clusters', []))} clusters")
    else:
        logger.warning(f"clusters.yaml not found at {clusters_file}")
        config["clusters"] = {"clusters": [], "ui": {}}

    # Load vault config
    vault_file = config_dir / "vault.yaml"
    if vault_file.exists():
        with open(vault_file, "r") as f:
            vault_raw = yaml.safe_load(f)
        config["vault"] = _resolve_env_vars(vault_raw)
        logger.info("Loaded vault config")
    else:
        logger.warning(f"vault.yaml not found at {vault_file}")
        config["vault"] = {"vault": {}}

    return config
