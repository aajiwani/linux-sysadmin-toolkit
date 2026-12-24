#!/usr/bin/env bash
set -euo pipefail

echo "========================================================"
echo "   Fedora Workstation Gaming, Lutris & Clock Checklist"
echo "========================================================"
echo ""
echo "[1/5] Checking System Clock & RTC Sync (Dual-Boot Safe)..."
timedatectl status | grep -E "Local time|Universal time|System clock synchronized|RTC in local TZ" || true

echo ""
echo "[2/5] Checking RPM Fusion & Multimedia/Mesa Drivers..."
dnf repolist 2>/dev/null | grep -iE "rpmfusion|fedora-cisco" || echo "  -> RPM Fusion not detected."
if command -v vulkaninfo >/dev/null 2>&1; then
    vulkaninfo --summary 2>/dev/null | grep -E "deviceName|apiVersion|driverVersion" || true
else
    echo "  -> vulkan-tools not installed (install via: sudo dnf install vulkan-tools mesa-demos)"
fi

echo ""
echo "[3/5] Checking Lutris, Wine, Winetricks & Gaming Packages..."
for pkg in lutris wine winetricks gamemode mangohud; do
    if command -v "$pkg" >/dev/null 2>&1; then
        echo "  -> OK (native): $pkg"
    fi
done
flatpak list --app 2>/dev/null | grep -iE "lutris|protonplus|protonup|steam|bottles" || true

echo ""
echo "[4/5] Checking Clipboard Utilities (Wayland/X11)..."
for tool in wl-copy xclip xsel; do
    if command -v "$tool" >/dev/null 2>&1; then
        echo "  -> OK: $tool is installed"
    fi
done

echo ""
echo "[5/5] Intel Integrated Graphics & Controller Reminders:"
echo "  -> Use Proton-CachyOS + PROTON_DXVK_SAREK=1 %command% for DX11 games on older Intel iGPUs."
echo "  -> Keep 8BitDo controller in X-Input mode and cap resolution at 1280x720 (720p)."
echo ""
read -rp "Press Enter to exit..."
