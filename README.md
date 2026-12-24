# linux-sysadmin-toolkit

A lightweight, cross-distro desktop utility for **Bazzite**, **Fedora Workstation**, and **Zorin OS** designed to make Linux troubleshooting and game compatibility checks effortless with AI assistants.

## Features
- **Search Game Applicability (AI Prompt Generator):** Enter any game title and click **Copy Search Prompt** to automatically inject your live DMI hardware model, CPU, GPU, Vulkan/OpenGL versions, RAM, free disk space, OS/desktop session, and TV/8BitDo controller preferences straight to your clipboard.
- **Live System State Manager:** View and copy a clean diagnostic snapshot (`Copy Full System Report`) of your kernel, hardware, Mesa/Vulkan drivers, and package status (`rpm-ostree`, `dnf`/RPM Fusion, or `apt`/Flatpak).
- **Distro-Aware Gaming & Lutris Checklists:** Built-in terminal audit scripts tailored for Bazzite, Fedora Workstation, and Zorin OS (including pre-Bazzite UEFI & partition checks).

## Repository Structure
```text
linux-sysadmin-toolkit/
├── system-state-manager.py      # Main GUI app (auto-detects Bazzite, Fedora, Zorin)
├── install.sh                   # Auto-detecting installer + dependency setup
├── uninstall.sh                 # Cleanly removes current and legacy v1/v2 installs
├── checklists/
│   ├── bazzite.sh               # Bazzite Vulkan, ProtonPlus & TV console checklist
│   ├── fedora.sh                # Fedora RTC clock, RPM Fusion & Lutris checklist
│   └── zorin.sh                 # Zorin pre-Bazzite UEFI, disk & Lutris audit
├── icons/
│   ├── system-state-manager.png
│   └── lutris-checklist.png
└── docs/
    └── toolkit-guide.pdf
```

## Quick Install / Upgrade
```bash
git clone https://github.com/aajiwani/linux-sysadmin-toolkit.git
cd linux-sysadmin-toolkit
chmod +x install.sh uninstall.sh checklists/*.sh
./uninstall.sh   # Optional: removes any older v1/v2 installs first
./install.sh
```

## Troubleshooting
- **App doesn't open on Fedora:** Ensure `python3-tkinter` is installed (`sudo dnf install python3-tkinter`), which `./install.sh` now handles automatically.
- **Run directly without installing:** `python3 system-state-manager.py`
