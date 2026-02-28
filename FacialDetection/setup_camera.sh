#!/bin/bash
# macOS Camera Setup Helper
# This script provides instructions for enabling camera access on macOS

echo "=================================="
echo "macOS Camera Access Setup Helper"
echo "=================================="
echo ""

echo "📋 Step 1: Enable Camera Access for Terminal"
echo "   Go to: System Settings"
echo "   Path: Privacy & Security > Camera"
echo "   Action: Add Terminal or your Python editor to the list"
echo ""

echo "📋 Step 2: Enable Full Disk Access (if needed)"
echo "   Go to: System Settings"
echo "   Path: Privacy & Security > Full Disk Access"
echo "   Action: Add Terminal to the list"
echo ""

echo "📋 Step 3: Test Camera Access"
echo "   Run: python src/camera_utils.py"
echo "   This will:"
echo "   - List available cameras"
echo "   - Show camera properties"
echo "   - Test camera stream (5 seconds)"
echo ""

echo "📋 Step 4: Run Facial Recognition with Camera"
echo "   Run: python src/main.py --mode video --camera 0"
echo "   Options:"
echo "     --camera 0   (default, usually built-in camera)"
echo "     --camera 1   (external camera if connected)"
echo ""

echo "❓ Troubleshooting:"
echo "   Q: 'Cannot open camera' error"
echo "   A: Check Privacy & Security > Camera settings"
echo ""
echo "   Q: Another app is using the camera"
echo "   A: Close FaceTime, Zoom, or other apps using camera"
echo ""
echo "   Q: Need to restart"
echo "   A: Try closing and reopening the application"
echo ""

echo "✓ Setup complete! Test camera access:"
cd "$(dirname "$0")/.."
source .venv/bin/activate
python src/camera_utils.py
