#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$HOME/.local/share/linux-sysadmin-toolkit"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/128x128/apps"

echo "Cleaning up unified and legacy Sysadmin Toolkit installations..."

# Unified paths
rm -rf "$APP_DIR"
rm -f "$BIN_DIR/linux-state-manager" "$BIN_DIR/linux-lutris-checklist"
rm -f "$DESKTOP_DIR/linux-system-state-manager.desktop" "$DESKTOP_DIR/linux-lutris-checklist.desktop"
rm -f "$ICON_DIR/linux-system-state-manager.png" "$ICON_DIR/linux-lutris-checklist.png"

# Legacy distro-specific paths (Fedora / Bazzite / Zorin v1 & v2)
for p in fedora bazzite zorin; do
    rm -rf "$HOME/.local/share/${p}-sysadmin-toolkit"
    rm -f "$BIN_DIR/${p}-state-manager" "$BIN_DIR/${p}-lutris-checklist"
    rm -f "$DESKTOP_DIR/${p}-system-state-manager.desktop" "$DESKTOP_DIR/${p}-lutris-checklist.desktop"
    rm -f "$ICON_DIR/${p}-system-state-manager.png" "$ICON_DIR/${p}-lutris-checklist.png"
done

rm -f "$DESKTOP_DIR/system-state-manager.desktop" "$DESKTOP_DIR/lutris-checklist.desktop"
rm -f "$BIN_DIR/system-state-manager" "$BIN_DIR/lutris-checklist"

update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo "All legacy and current toolkit files removed cleanly!"
