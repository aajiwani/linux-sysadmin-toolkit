# Linux Sysadmin Toolkit

A lightweight, single-instance desktop companion for Bazzite, Fedora Workstation, and Zorin OS that gathers hardware diagnostics, tracks system tweaks, and launches AI-assisted game compatibility checks.

## What It Does
- **Direct AI Game Search**: Type a game title to open Google AI Mode or Brave Leo in your default browser (or copy the prompt) with your live CPU, GPU, Vulkan/Mesa, RAM, storage, OS, and TV/controller preferences attached.
- **Live System State Manager:** View and copy a clean diagnostic snapshot (`Copy System Report`) of your kernel, hardware, Mesa/Vulkan drivers, and package status (`rpm-ostree`, `dnf`/RPM Fusion, or `apt`/Flatpak).
- **Interactive Lutris Checklist**: Follow an 8-step setup workflow when adding non-Steam games in Lutris, with progress tracking and Markdown export.
- **Persistent Tinker Notes**: Log timestamped tweaks in `~/.local/share/linux-sysadmin-toolkit/tinker-notes.md` and optionally include recent notes in AI queries.
- **Single-Instance Focus**: Re-launching from desktop search focuses the active window.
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
chmod +x install.sh uninstall.sh system-state-manager.py checklists/*.sh
./uninstall.sh   # Optional: removes any older v1/v2 installs first
./install.sh
```

## Upgrade or Remove
```bash
git pull
./uninstall.sh && ./install.sh
```

## Troubleshooting
- **App doesn't open on Fedora:** Ensure `python3-tkinter` is installed (`sudo dnf install python3-tkinter`), which `./install.sh` now handles automatically.
- **Run directly without installing:** `python3 system-state-manager.py`

## Screenshots

| System State & AI Search | Interactive Lutris Checklist | Tinker Notes & History |
| :---: | :---: | :---: |
| ![System State](screenshots/system-state.png) | ![Lutris Checklist](screenshots/lutris-checklist.png) | ![Tinker Notes](screenshots/tinker-notes.png) |

