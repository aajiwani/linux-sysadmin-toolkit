#!/usr/bin/env python3
"""
Unified Linux System State Manager, Interactive Lutris Game Checklist & Prompt Generator
Supports Bazzite (rpm-ostree), Fedora Workstation (DNF), and Zorin OS (APT).
"""
import os
import shutil
import subprocess
import sys

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except ImportError:
    msg = (
        "python3-tkinter is missing!\n\n"
        "Install it with:\n"
        "  - Fedora : sudo dnf install python3-tkinter\n"
        "  - Zorin  : sudo apt install python3-tk\n"
    )
    print(msg, file=sys.stderr)
    if shutil.which("zenity"):
        subprocess.run(["zenity", "--error", "--title=Missing Dependency", "--text=" + msg])
    elif shutil.which("notify-send"):
        subprocess.run(["notify-send", "System State Manager Error", "python3-tkinter is missing. Run install.sh."])
    sys.exit(1)


def run_cmd(cmd: str) -> str:
    try:
        return subprocess.check_output(
            cmd, shell=True, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return ""


def detect_distro(os_name: str) -> str:
    lower = os_name.lower()
    if "bazzite" in lower or shutil.which("rpm-ostree") is not None:
        return "bazzite"
    if "fedora" in lower or shutil.which("dnf") is not None:
        return "fedora"
    return "zorin"


def get_system_profile() -> dict:
    os_name = run_cmd("grep '^PRETTY_NAME=' /etc/os-release | cut -d'=' -f2 | tr -d '\"'") or "Linux"
    distro = detect_distro(os_name)
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "Unknown")
    session_type = os.environ.get("XDG_SESSION_TYPE", "Unknown")

    device_model = run_cmd("cat /sys/devices/virtual/dmi/id/product_version 2>/dev/null")
    device_family = run_cmd("cat /sys/devices/virtual/dmi/id/product_family 2>/dev/null")
    hardware = f"{device_family} {device_model}".strip() or "Linux Laptop/PC"

    cpu = run_cmd("lscpu | awk -F: '/Model name/ {gsub(/^[ \t]+/, \"\", $2); print $2; exit}'") or "Unknown CPU"
    gpu = run_cmd("lspci | grep -iE 'vga|3d|display' | head -n1 | cut -d':' -f3- | xargs") or "Unknown GPU"

    ram_total = run_cmd("free -h | awk '/^Mem:/ {print $2}'") or "Unknown"
    ram_avail = run_cmd("free -h | awk '/^Mem:/ {print $7}'") or "Unknown"

    try:
        du = shutil.disk_usage(os.path.expanduser("~"))
        disk_free = f"{round(du.free / (1024**3), 1)} GB free of {round(du.total / (1024**3), 1)} GB"
    except Exception:
        disk_free = "Unknown"

    kernel = run_cmd("uname -r") or "Unknown"
    # Fix Vulkan parsing: vulkaninfo --summary uses '=' (e.g. apiVersion = 1.4.363)
    vulkan = run_cmd("vulkaninfo --summary 2>/dev/null | awk -F'[=:]' '/apiVersion/ {gsub(/^[ \t]+/, \"\", $2); print $2; exit}'")
    mesa = run_cmd("glxinfo -B 2>/dev/null | awk -F: '/OpenGL version string/ {gsub(/^[ \t]+/, \"\", $2); print $2; exit}'")
    flatpak_count = run_cmd("flatpak list --app 2>/dev/null | wc -l") or "0"

    if distro == "bazzite":
        sys_pkg_info = run_cmd("rpm-ostree status --booted 2>/dev/null | grep -E 'Version:|BaseCommit:' | xargs") or "rpm-ostree immutable image"
        pkg_summary = f"Immutable Image ({sys_pkg_info}) | Flatpaks: {flatpak_count}"
    elif distro == "fedora":
        rpm_fusion = "Enabled" if run_cmd("dnf repolist 2>/dev/null | grep -i rpmfusion") else "Not detected"
        pkg_summary = f"DNF Workstation | RPM Fusion: {rpm_fusion} | Flatpaks: {flatpak_count}"
    else:
        apt_upgradable = run_cmd("apt list --upgradable 2>/dev/null | grep -c '/'") or "0"
        pkg_summary = f"APT Upgradable: {apt_upgradable} | Flatpaks: {flatpak_count}"

    return {
        "hardware": hardware,
        "os": f"{os_name} ({desktop} / {session_type})",
        "distro": distro,
        "kernel": kernel,
        "cpu": cpu,
        "gpu": gpu,
        "vulkan": vulkan or "Not detected",
        "mesa": mesa or "Not detected",
        "ram": f"{ram_total} total ({ram_avail} available)",
        "storage": disk_free,
        "pkg_summary": pkg_summary,
    }


LUTRIS_INSTALL_STEPS = [
    (
        "1. Prepare Clean Game Folder & Wine Prefix",
        "Create a dedicated folder inside ~/Games/<game-slug> and avoid spaces or special characters in folder names."
    ),
    (
        "2. Check Architecture & Runner (Wine-GE / UMU / Proton)",
        "In Lutris -> Add locally installed game -> Runner: Wine. Select Wine-GE / UMU-Proton via ProtonPlus; set 32-bit prefix only for older x86 titles."
    ),
    (
        "3. Point Executable & Working Directory",
        "Under Game Options, set Executable to the game's .exe (not the uninstaller) and verify Working Directory matches the game folder."
    ),
    (
        "4. Configure Graphics (DXVK / DXVK-Sarek / WineD3D)",
        "Under Runner Options: enable DXVK for DirectX 9-11. On older Intel HD/UHD 620 iGPUs, add PROTON_DXVK_SAREK=1 (or toggle WineD3D if DXVK glitches)."
    ),
    (
        "5. Set Resolution, Virtual Desktop & Performance Mode",
        "Cap in-game resolution to 1280x720 (720p). Enable Lutris Windowed (Virtual Desktop) at 1280x720 if Wayland fullscreen crashes, and switch GNOME Power Mode to Performance."
    ),
    (
        "6. Install Missing Dependencies via Winetricks",
        "If the game fails on launch, click the Wine glass icon -> Winetricks -> Install Windows DLLs (e.g., vcrun2019, d3dx9, physx, directplay)."
    ),
    (
        "7. Verify Controller (8BitDo X-Input) & Audio",
        "Ensure 8BitDo is in X-Input mode before launching. Test controller buttons and HDMI/speaker audio routing in the main menu."
    ),
    (
        "8. Add Steam Shortcut & Custom Cover Art",
        "Right-click game in Lutris -> Create Steam Shortcut (if using Flatpak Lutris, grant Steam path access in Flatseal) so it launches from Steam Big Picture."
    ),
]


def copy_to_clipboard(root: tk.Tk, text: str) -> bool:
    for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
        if shutil.which(cmd[0]):
            try:
                subprocess.run(cmd, input=text, text=True, check=True)
                return True
            except Exception:
                pass
    try:
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        return True
    except Exception:
        return False


class SystemStateManagerApp:
    def __init__(self, root: tk.Tk, initial_tab: int = 0):
        self.root = root
        self.specs = get_system_profile()
        title_map = {"bazzite": "Bazzite", "fedora": "Fedora Workstation", "zorin": "Zorin OS"}
        distro_label = title_map.get(self.specs["distro"], "Linux")
        self.root.title(f"{distro_label} System State Manager & Lutris Game Checklist")
        self.root.geometry("800x730")
        self.root.minsize(700, 620)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        main_frame = ttk.Frame(root, padding=14)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame,
            text=f"{distro_label} System State & Game Compatibility Toolkit",
            font=("Sans", 13, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        # --- SECTION 1: Search Game Applicability (Always visible at top) ---
        game_frame = ttk.LabelFrame(
            main_frame,
            text="Search Game Applicability (AI Chat Prompt Generator)",
            padding=12,
        )
        game_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(
            game_frame,
            text="Enter a game title to copy a full hardware-aware playability prompt for your AI chat:",
        ).pack(anchor="w")

        input_row = ttk.Frame(game_frame)
        input_row.pack(fill="x", pady=(6, 6))

        self.game_var = tk.StringVar()
        self.game_entry = ttk.Entry(input_row, textvariable=self.game_var, font=("Sans", 10))
        self.game_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.game_entry.bind("<Return>", lambda _e: self.on_copy_game_prompt())

        ttk.Button(
            input_row,
            text="Copy Search Prompt",
            command=self.on_copy_game_prompt,
        ).pack(side="right")

        self.prompt_status_var = tk.StringVar(
            value="Auto-injects live CPU, GPU, Vulkan/Mesa, RAM, Storage, OS, and TV/8BitDo setup."
        )
        ttk.Label(
            game_frame,
            textvariable=self.prompt_status_var,
            foreground="#2563EB",
        ).pack(anchor="w")

        # --- SECTION 2: Tabbed Notebook (System State + Interactive Lutris Checklist) ---
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))

        # Tab 1: System State Report
        state_tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(state_tab, text="System State & Hardware")

        self.report_text = tk.Text(state_tab, height=15, wrap="word", font=("Monospace", 9))
        self.report_text.pack(fill="both", expand=True)

        # Tab 2: Interactive Lutris Game Installation Checklist
        checklist_tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(checklist_tab, text="Lutris Game Install Checklist")

        top_bar = ttk.Frame(checklist_tab)
        top_bar.pack(fill="x", pady=(0, 6))

        ttk.Label(
            top_bar,
            text="Interactive step-by-step checklist when adding & configuring a game in Lutris:",
            font=("Sans", 9, "bold"),
        ).pack(side="left")

        self.progress_var = tk.StringVar(value="0 / 8 completed")
        ttk.Label(top_bar, textvariable=self.progress_var, foreground="#16A34A", font=("Sans", 9, "bold")).pack(side="right")

        # Scrollable checklist canvas
        canvas = tk.Canvas(checklist_tab, highlightthickness=0)
        scrollbar = ttk.Scrollbar(checklist_tab, orient="vertical", command=canvas.yview)
        self.steps_frame = ttk.Frame(canvas)

        self.steps_frame.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.steps_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.check_vars = []
        for title, desc in LUTRIS_INSTALL_STEPS:
            var = tk.BooleanVar(value=False)
            self.check_vars.append((var, title, desc))
            item_box = ttk.Frame(self.steps_frame, padding=(4, 4))
            item_box.pack(fill="x", anchor="w")

            cb = ttk.Checkbutton(
                item_box,
                text=title,
                variable=var,
                command=self.update_checklist_progress,
            )
            cb.pack(anchor="w")
            ttk.Label(
                item_box,
                text=f"    {desc}",
                wraplength=690,
                foreground="#475569",
                font=("Sans", 8),
            ).pack(anchor="w")

        checklist_actions = ttk.Frame(checklist_tab)
        checklist_actions.pack(fill="x", pady=(6, 0))
        ttk.Button(checklist_actions, text="Reset Checklist", command=self.reset_checklist).pack(side="left", padx=(0, 6))
        ttk.Button(checklist_actions, text="Copy Checklist as Markdown", command=self.copy_checklist_markdown).pack(side="left")

        if initial_tab == 1:
            self.notebook.select(1)

        # --- SECTION 3: Quick Actions (with explicit padding so text never clips) ---
        btn_row = ttk.Frame(main_frame)
        btn_row.pack(fill="x", pady=(2, 0))

        ttk.Button(btn_row, text="Refresh Info", command=self.refresh_all, padding=(10, 4)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Copy System Report", command=self.on_copy_full_report, padding=(10, 4)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="CLI System Audit", command=self.launch_cli_checklist, padding=(10, 4)).pack(side="left", padx=(0, 6))

        upd_label = {
            "bazzite": "ujust Update",
            "fedora": "DNF & Flatpak Update",
            "zorin": "APT & Flatpak Update",
        }[self.specs["distro"]]
        ttk.Button(btn_row, text=upd_label, command=self.run_system_update, padding=(10, 4)).pack(side="right")

        self.refresh_all()

    def update_checklist_progress(self):
        done = sum(1 for var, _, _ in self.check_vars if var.get())
        total = len(self.check_vars)
        self.progress_var.set(f"{done} / {total} completed")

    def reset_checklist(self):
        for var, _, _ in self.check_vars:
            var.set(False)
        self.update_checklist_progress()

    def copy_checklist_markdown(self):
        game = self.game_var.get().strip() or "Lutris Game Setup"
        lines = [f"### Lutris Game Installation Checklist: {game}"]
        for var, title, desc in self.check_vars:
            mark = "x" if var.get() else " "
            lines.append(f"- [{mark}] **{title}**: {desc}")
        if copy_to_clipboard(self.root, "\n".join(lines)):
            self.prompt_status_var.set("Copied Lutris installation checklist (Markdown) to clipboard!")

    def format_full_report(self) -> str:
        s = self.specs
        note_map = {
            "bazzite": "Currently running Bazzite OS.",
            "fedora": "Currently running Fedora Workstation.",
            "zorin": "Currently running Zorin OS (diagnostic snapshot to prepare Bazzite migration).",
        }
        return (
            f"=== SYSTEM STATE REPORT ===\n"
            f"Status Note : {note_map[s['distro']]}\n"
            f"Hardware    : {s['hardware']}\n"
            f"OS/Desktop  : {s['os']}\n"
            f"Kernel      : {s['kernel']}\n"
            f"CPU         : {s['cpu']}\n"
            f"GPU         : {s['gpu']}\n"
            f"Vulkan API  : {s['vulkan']}\n"
            f"OpenGL/Mesa : {s['mesa']}\n"
            f"Memory      : {s['ram']}\n"
            f"Storage     : {s['storage']}\n"
            f"Packages    : {s['pkg_summary']}\n"
        )

    def refresh_all(self):
        self.specs = get_system_profile()
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", self.format_full_report())

    def on_copy_game_prompt(self):
        self.specs = get_system_profile()
        title = self.game_var.get().strip() or "[Insert Game Title]"
        s = self.specs
        env_map = {
            "bazzite": "Target OS: Bazzite (GNOME desktop image, no Steam Gaming Mode)",
            "fedora": f"Target OS: {s['os']} (Fedora Workstation desktop gaming via Steam/Lutris)",
            "zorin": f"Current OS: {s['os']} (Preparing to migrate this exact machine to Bazzite GNOME)",
        }
        prompt = (
            f"Hardware & Live System Profile:\n"
            f"- Device: {s['hardware']}\n"
            f"- {env_map[s['distro']]}\n"
            f"- CPU: {s['cpu']}\n"
            f"- GPU: {s['gpu']} (Vulkan: {s['vulkan']} | OpenGL: {s['mesa']})\n"
            f"- RAM: {s['ram']}\n"
            f"- Storage: {s['storage']}\n"
            f"- Play Style: Connected via HDMI to a TV (Single Display) using an 8BitDo controller in X-Input mode.\n"
            f"- Goal: Prioritize smooth, playable performance (720p, 30-60 FPS) over visual fidelity. "
            f"Flag any blockers such as Linux kernel-level anti-cheat, heavy DirectX 12 requirements, or missing Vulkan 1.3 support "
            f"(note if Proton-CachyOS + PROTON_DXVK_SAREK=1 helps), and recommend lighter PC versions or PS2/PS3/Switch emulator alternatives when better.\n\n"
            f"My question: How well will '{title}' run on this machine, and what are the best settings, launch options, or alternatives?"
        )
        if copy_to_clipboard(self.root, prompt):
            self.prompt_status_var.set(f"Copied search prompt for '{title}' to clipboard! Ready to paste into chat.")
        else:
            messagebox.showwarning("Clipboard", "Could not access system clipboard automatically.")

    def on_copy_full_report(self):
        self.refresh_all()
        report = self.format_full_report()
        if copy_to_clipboard(self.root, report):
            self.prompt_status_var.set("Copied full live hardware & system report to clipboard!")

    def launch_cli_checklist(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        checklist = os.path.join(script_dir, "checklists", f"{self.specs['distro']}.sh")
        if os.path.exists(checklist):
            for term in ("ptyxis", "gnome-terminal", "kgx", "konsole", "xfce4-terminal", "xterm"):
                if shutil.which(term):
                    if term in ("gnome-terminal", "ptyxis"):
                        subprocess.Popen([term, "--", "bash", checklist])
                    else:
                        subprocess.Popen([term, "-e", f"bash '{checklist}'"])
                    return
        messagebox.showinfo("Checklist", f"Run in terminal: bash {checklist}")

    def run_system_update(self):
        cmd_map = {
            "bazzite": "ujust update",
            "fedora": "sudo dnf upgrade --refresh && flatpak update",
            "zorin": "sudo apt update && sudo apt upgrade && flatpak update",
        }
        cmd = cmd_map[self.specs["distro"]]
        shell_cmd = f'{cmd}; read -p "Press Enter to close..."'
        for term in ("ptyxis", "gnome-terminal", "kgx", "konsole", "xfce4-terminal", "xterm"):
            if shutil.which(term):
                if term in ("gnome-terminal", "ptyxis"):
                    subprocess.Popen([term, "--", "bash", "-c", shell_cmd])
                else:
                    subprocess.Popen([term, "-e", f"bash -c '{shell_cmd}'"])
                return
        messagebox.showinfo("Update Command", f"Run in terminal: {cmd}")


if __name__ == "__main__":
    start_tab = 1 if "--checklist" in sys.argv else 0
    root = tk.Tk()
    app = SystemStateManagerApp(root, initial_tab=start_tab)
    root.mainloop()
