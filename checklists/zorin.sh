#!/usr/bin/env bash
set -euo pipefail

echo "========================================================"
echo "   Zorin OS Pre-Bazzite Audit & Lutris Checklist"
echo "========================================================"
echo ""
echo "[1/5] Hardware & BIOS/UEFI Mode Check (Critical for Bazzite)..."
if [ -d /sys/firmware/efi ]; then
    echo "  -> Boot Mode: UEFI (Ready for Bazzite)"
else
    echo "  -> WARNING: Legacy BIOS detected! Switch firmware to UEFI before installing Bazzite."
fi
echo "  -> Product Family : $(cat /sys/devices/virtual/dmi/id/product_family 2>/dev/null || echo Unknown)"
echo "  -> Product Version: $(cat /sys/devices/virtual/dmi/id/product_version 2>/dev/null || echo Unknown)"

echo ""
echo "[2/5] Disk Partition & Free Space Overview..."
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT | grep -E "NAME|nvme|sd|/" || true

echo ""
echo "[3/5] Checking Vulkan, Mesa & 32-bit Graphics Support..."
if command -v vulkaninfo >/dev/null 2>&1; then
    vulkaninfo --summary 2>/dev/null | grep -E "deviceName|apiVersion|driverVersion" || true
else
    echo "  -> vulkan-tools not installed (install via: sudo apt install vulkan-tools mesa-utils)"
fi

echo ""
echo "[4/5] Checking Lutris & Flatpak Setup on Zorin..."
flatpak list --app 2>/dev/null | grep -iE "lutris|protonplus|protonup|steam" || echo "  -> Check if Lutris is installed via APT or Flatpak."

echo ""
echo "[5/5] Remote Prep Checklist Before Flashing Bazzite:"
echo "  -> Back up local game saves, ROMs, and ~/Games folders to external storage."
echo "  -> Note whether Windows dual-boot exists on the drive."
echo "  -> Use the System State Manager GUI to copy your hardware report or game prompt!"
echo ""
read -rp "Press Enter to exit..."
