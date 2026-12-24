#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$HOME/.local/share/linux-sysadmin-toolkit"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/128x128/apps"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Auto-detect distro
DISTRO="zorin"
PRETTY="Linux"
if [ -f /etc/os-release ]; then
    . /etc/os-release
    PRETTY="${NAME:-Linux}"
    case "${ID:-}" in
        bazzite*) DISTRO="bazzite" ;;
        fedora*)  DISTRO="fedora" ;;
        zorin*|ubuntu*|debian*) DISTRO="zorin" ;;
    esac
fi
if command -v rpm-ostree >/dev/null 2>&1; then
    DISTRO="bazzite"
fi

echo "Detected OS: $PRETTY (profile: $DISTRO)"

# Install required runtime dependencies per distro
if [ "$DISTRO" = "fedora" ] && command -v dnf >/dev/null 2>&1; then
    echo "Installing Fedora dependencies (python3-tkinter, wl-clipboard, xclip, vulkan-tools, mesa-demos)..."
    sudo dnf install -y -q python3-tkinter wl-clipboard xclip vulkan-tools mesa-demos || true
elif [ "$DISTRO" = "zorin" ] && command -v apt >/dev/null 2>&1; then
    echo "Installing Zorin/Debian dependencies (python3-tk, xclip, wl-clipboard, mesa-utils, vulkan-tools)..."
    sudo apt update -qq || true
    sudo apt install -y -qq python3-tk xclip wl-clipboard mesa-utils vulkan-tools || true
fi

mkdir -p "$APP_DIR/checklists" "$BIN_DIR" "$DESKTOP_DIR" "$ICON_DIR"

cp "$SCRIPT_DIR/system-state-manager.py" "$APP_DIR/"
cp "$SCRIPT_DIR/checklists/"*.sh "$APP_DIR/checklists/"
cp "$SCRIPT_DIR/uninstall.sh" "$APP_DIR/"
chmod +x "$APP_DIR/system-state-manager.py" "$APP_DIR/checklists/"*.sh "$APP_DIR/uninstall.sh"

cp "$SCRIPT_DIR/icons/system-state-manager.png" "$ICON_DIR/linux-system-state-manager.png"
cp "$SCRIPT_DIR/icons/lutris-checklist.png" "$ICON_DIR/linux-lutris-checklist.png"

ln -sf "$APP_DIR/system-state-manager.py" "$BIN_DIR/linux-state-manager"
ln -sf "$APP_DIR/checklists/${DISTRO}.sh" "$BIN_DIR/linux-lutris-checklist"

cat > "$DESKTOP_DIR/linux-system-state-manager.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=System State Manager
Comment=Inspect live hardware state and generate AI game compatibility prompts
Exec=/usr/bin/python3 $APP_DIR/system-state-manager.py
Icon=linux-system-state-manager
Terminal=false
Categories=System;Utility;
StartupWMClass=linux-sysadmin-toolkit
EOF

cat > "$DESKTOP_DIR/linux-lutris-checklist.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Gaming & Lutris Checklist
Comment=Verify Vulkan, Proton, clock sync, and gaming setup in GUI
Exec=/usr/bin/python3 $APP_DIR/system-state-manager.py --checklist
Icon=linux-lutris-checklist
Terminal=false
Categories=System;Utility;
StartupWMClass=linux-sysadmin-toolkit
EOF

update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo "Installation complete! Both 'System State Manager' and 'Gaming & Lutris Checklist' now open in the GUI."
