#!/usr/bin/env bash
set -euo pipefail

echo "========================================================"
echo "   Bazzite Gaming, Lutris & TV Console Checklist"
echo "========================================================"
echo ""
echo "[1/5] Checking Vulkan & Intel/AMD GPU Drivers..."
if command -v vulkaninfo >/dev/null 2>&1; then
    vulkaninfo --summary 2>/dev/null | grep -E "deviceName|apiVersion|driverVersion" || true
else
    echo "  -> vulkaninfo not found."
fi

echo ""
echo "[2/5] Checking Flatpak Lutris & ProtonPlus..."
flatpak list --app | grep -iE "lutris|protonplus|protonup|emudeck|pcsx2|rpcs3|ryujinx" || echo "  -> No gaming Flatpaks detected yet."

echo ""
echo "[3/5] Checking Clipboard Utilities (Wayland/X11)..."
for tool in wl-copy xclip xsel; do
    if command -v "$tool" >/dev/null 2>&1; then
        echo "  -> OK: $tool is installed"
    fi
done

echo ""
echo "[4/5] Intel UHD 620 / Older iGPU Launch Tips:"
echo "  -> Install Proton-CachyOS via ProtonPlus."
echo "  -> Use Steam Launch Option: PROTON_DXVK_SAREK=1 %command%"
echo "  -> Set game resolution to 1280x720 (720p) for smooth 30-60 FPS."

echo ""
echo "[5/5] TV Console & 8BitDo Checklist:"
echo "  -> Switch 8BitDo controller to X-Input mode."
echo "  -> Set GNOME Displays -> Single Display (TV) when HDMI is plugged in."
echo "  -> Enable Steam Big Picture Mode on startup + Guide Button Focuses Steam."
echo ""
read -rp "Press Enter to exit..."
