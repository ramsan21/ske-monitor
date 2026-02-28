#!/bin/bash
# ============================================================
# SKE Monitor - Local Installation Script
# For office network / developer machine setup
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV_DIR="${PROJECT_DIR}/.venv"

echo "============================================"
echo " SKE Monitor - Installation"
echo "============================================"
echo ""

# Check Python version
PYTHON_CMD=""
for cmd in python3 python python3.9 python3.10 python3.11; do
    if command -v "$cmd" &>/dev/null; then
        PYTHON_VERSION=$("$cmd" --version 2>&1 | grep -oP '3\.\d+')
        MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
        MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)
        if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 9 ]; then
            PYTHON_CMD="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON_CMD" ]; then
    echo "ERROR: Python 3.9+ is required. Install from https://www.python.org/"
    exit 1
fi

echo "Using Python: $PYTHON_CMD ($($PYTHON_CMD --version))"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
"$PYTHON_CMD" -m venv "$VENV_DIR"
echo "Virtual environment created at $VENV_DIR"
echo ""

# Activate and install
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ACTIVATE="$VENV_DIR/Scripts/activate"
    PIP="$VENV_DIR/Scripts/pip"
    PYTHON="$VENV_DIR/Scripts/python"
else
    ACTIVATE="$VENV_DIR/bin/activate"
    PIP="$VENV_DIR/bin/pip"
    PYTHON="$VENV_DIR/bin/python"
fi

echo "Upgrading pip..."
"$PIP" install --upgrade pip --quiet

echo "Installing dependencies..."
"$PIP" install -r "$PROJECT_DIR/requirements.txt"
echo ""

# Copy .env if not present
if [ ! -f "$PROJECT_DIR/.env" ]; then
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo "Created .env from .env.example"
    echo "!! IMPORTANT: Edit .env and fill in your credentials before running !!"
    echo ""
fi

echo "============================================"
echo " Installation Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your cluster passwords and Vault credentials"
echo "  2. Run: source .venv/bin/activate  (Linux/Mac)"
echo "     OR:  .venv\\Scripts\\activate.bat  (Windows)"
echo "  3. Run: python main.py"
echo ""
