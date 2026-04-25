#!/usr/bin/env bash
# install.sh — Ubuntu setup for IMU Sim CLI
# Run once:  bash install.sh

set -e

echo ""
echo "=== IMU Sim CLI — Ubuntu Installer ==="
echo ""

# 1. Python 3 check
if ! command -v python3 &>/dev/null; then
    echo "[!] Python 3 not found. Installing..."
    sudo apt-get update -qq && sudo apt-get install -y python3 python3-pip
fi
PYVER=$(python3 --version 2>&1)
echo "[✓] $PYVER"

# 2. pip
if ! command -v pip3 &>/dev/null; then
    sudo apt-get install -y python3-pip
fi
echo "[✓] pip3 ready"

# 3. Python packages
pip3 install --user -r requirements.txt
echo "[✓] Python packages installed"

# 4. Serial port permissions (add user to dialout group)
if ! groups $USER | grep -q dialout; then
    echo "[!] Adding $USER to dialout group for serial access..."
    sudo usermod -aG dialout $USER
    echo "    You must LOG OUT and back in for this to take effect."
else
    echo "[✓] User already in dialout group"
fi

# 5. Make main.py executable
chmod +x main.py
echo "[✓] main.py is executable"

echo ""
echo "=== Setup complete ==="
echo ""
echo "Run the simulator:"
echo "  python3 main.py          # interactive menu"
echo "  python3 main.py --demo   # demo (no hardware)"
echo "  python3 main.py --list   # list simulators"
echo ""
