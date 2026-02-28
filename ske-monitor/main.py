#!/usr/bin/env python3
"""
SKE Monitor - Main Entry Point
High-performance SKE cluster monitoring and Vault secrets management tool.

Usage:
    python main.py [--config CONFIG_DIR] [--debug]
"""

import sys
import os
import logging
import argparse
from pathlib import Path


def configure_logging(debug: bool = False):
    """Configure application logging."""
    level = logging.DEBUG if debug else logging.INFO
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    date_format = "%H:%M:%S"

    # Console handler with color (using colorlog if available)
    try:
        import colorlog
        handler = colorlog.StreamHandler()
        handler.setFormatter(colorlog.ColoredFormatter(
            "%(log_color)s" + log_format,
            datefmt=date_format,
            log_colors={
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_red",
            }
        ))
    except ImportError:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(handler)

    # Suppress noisy third-party loggers
    for noisy in ["kubernetes", "urllib3", "requests", "asyncio"]:
        logging.getLogger(noisy).setLevel(logging.WARNING)


def parse_args():
    parser = argparse.ArgumentParser(
        description="SKE Monitor - Kubernetes & Vault monitoring tool"
    )
    parser.add_argument(
        "--config", "-c",
        default=None,
        help="Path to config directory (default: ./config)"
    )
    parser.add_argument(
        "--debug", "-d",
        action="store_true",
        help="Enable debug logging"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    configure_logging(args.debug)
    logger = logging.getLogger(__name__)
    logger.info("Starting SKE Monitor...")

    # Ensure proper SSL handling for corporate environments
    import ssl
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # Load configuration
    try:
        # Add project root to path
        project_root = Path(__file__).parent
        sys.path.insert(0, str(project_root))

        from src.core.config_loader import load_config
        config_dir = args.config or str(project_root / "config")
        config = load_config(config_dir)
        logger.info("Configuration loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        # Use empty config - app will show unconfigured state
        config = {"clusters": {"clusters": [], "ui": {}}, "vault": {"vault": {}}}

    # Launch Qt application
    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt, QCoreApplication
        from PyQt6.QtGui import QFont

        # High DPI support
        QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)

        app = QApplication(sys.argv)
        app.setApplicationName("SKE Monitor")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("StandardChartered")

        # Set default font
        default_font = QFont("Segoe UI", 10)
        app.setFont(default_font)

        from src.ui.main_window import MainWindow
        window = MainWindow(config)
        window.show()

        logger.info("SKE Monitor UI launched")
        return app.exec()

    except ImportError as e:
        logger.critical(f"PyQt6 not installed: {e}")
        print(f"\nError: PyQt6 is required. Install with:\n  pip install -r requirements.txt\n")
        return 1
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
