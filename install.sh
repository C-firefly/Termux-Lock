#!/data/data/com.termux/files/usr/bin/bash

# ============================================================
# Termux Lock - Installation Script
# Created by C-Firefly 
#Version 1.5
# ============================================================

set -e

clear

echo "=============================================="
echo "             TERMUX LOCK INSTALLER"
echo "=============================================="
echo
echo "[*] Checking Termux environment..."

# ------------------------------------------------------------
# Check Termux
# ------------------------------------------------------------

if [ ! -d "/data/data/com.termux" ]; then
    echo
    echo "[!] This installer must be run inside Termux."
    exit 1
fi

echo "[✓] Termux detected."
echo

# ------------------------------------------------------------
# Update package repository
# ------------------------------------------------------------

echo "[*] Updating Termux packages..."
pkg update -y
pkg upgrade -y

echo
echo "[✓] Termux packages updated."
echo

# ------------------------------------------------------------
# Install required packages
# ------------------------------------------------------------

echo "[*] Installing required packages..."

pkg install -y python
pkg install -y termux-api
pkg install -y cmatrix

echo
echo "[✓] Required Termux packages installed."
echo

# ------------------------------------------------------------
# Check Python
# ------------------------------------------------------------

echo "[*] Checking Python..."

if ! command -v python >/dev/null 2>&1; then
    echo "[!] Python installation failed."
    exit 1
fi

echo "[✓] Python: $(python --version)"

# ------------------------------------------------------------
# Install Python dependency
# ------------------------------------------------------------

echo
echo "[*] Installing Python dependencies..."

python -m pip install rich

echo
echo "[✓] Python dependencies installed."
echo

# ------------------------------------------------------------
# Check Termux API
# ------------------------------------------------------------

echo "[*] Checking Termux:API..."

if command -v termux-fingerprint >/dev/null 2>&1; then
    echo "[✓] termux-fingerprint command is available."
else
    echo "[!] termux-fingerprint command was not found."
    echo "[!] Make sure the Termux:API app is installed."
fi

echo

# ------------------------------------------------------------
# Check cmatrix
# ------------------------------------------------------------

if command -v cmatrix >/dev/null 2>&1; then
    echo "[✓] cmatrix is available."
else
    echo "[!] cmatrix installation failed."
fi

echo

# ------------------------------------------------------------
# Make Python files executable
# ------------------------------------------------------------

if [ -f "lock_fingerprint.py" ]; then
    chmod +x lock_fingerprint.py
else
    echo "[!] lock_fingerprint.py is missing. Fingerprint features need it."
    exit 1
fi

if [ -f "setup-lock.py" ]; then
    chmod +x setup-lock.py
fi

if [ -f "termux-lock.py" ]; then
    chmod +x termux-lock.py
fi

if [ -f "termux-lock-config.py" ]; then
    chmod +x termux-lock-config.py
fi

# ------------------------------------------------------------
# Start Setup
# ------------------------------------------------------------

echo "=============================================="
echo "       INSTALLATION COMPLETED"
echo "=============================================="
echo
echo "Starting Termux Lock setup..."
echo

mkdir -p ~/.local/bin

cat > ~/.local/bin/Lock <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash

LOCK_DIR="$HOME/.my_bin/LOCK"
LOCK_FILE="$HOME/.local/bin/termux_lock/.lock_data.enc"

SETUP="$LOCK_DIR/setup-lock.py"
CONFIG="$LOCK_DIR/termux-lock-config.py"

# --------------------------------------------------
# Check Lock installation
# --------------------------------------------------

if [ ! -f "$SETUP" ]; then
    echo "Termux Lock is not installed."
    exit 1
fi

# --------------------------------------------------
# Lock already configured
# --------------------------------------------------

if [ -f "$LOCK_FILE" ]; then

    python "$CONFIG"

# --------------------------------------------------
# Lock not configured
# --------------------------------------------------

else

    python "$SETUP"

fi
EOF

chmod +x ~/.local/bin/Lock

sleep 2

if [ -f "setup-lock.py" ]; then
    python setup-lock.py
else
    echo "[!] setup-lock.py was not found."
    echo
    echo "Please make sure all project files are in the same directory."
    exit 1
fi