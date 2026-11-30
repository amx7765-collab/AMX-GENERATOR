
import os
import sys
import time
import random
from qr_generator import generate_qr
from config_manager import list_configs, delete_config
from operator_manager import show_operators
from settings_manager import select_operator
from operator_center import run_operator
from profile_manager import profile_menu
from dashboard import show_dashboard
from export_manager import export_menu
from backup_manager import backup_menu
from import_manager import import_menu
from config_inspector import inspect_configs
from health_manager import run_health_check
from wireguard_builder import build_wireguard
from search_manager import search_configs
from system_logger import show_logs, clear_logs
from datetime import datetime

# ==============================
# AMX NETWORK GENERATOR V2
# Professional Red Edition
# ==============================

R = "\033[91m"
BR = "\033[1;91m"
DARK = "\033[31m"
W = "\033[97m"
G = "\033[92m"
Y = "\033[93m"
GRAY = "\033[90m"
RESET = "\033[0m"
BOLD = "\033[1m"

VERSION = "2.0.0"
AUTHOR = "AMX"
START_TIME = datetime.now()


def clear():
    os.system("clear")


def line():
    print(R + "━" * 46 + RESET)


def header():
    print(BR + r"""
       █████╗ ███╗   ███╗██╗  ██╗
      ██╔══██╗████╗ ████║╚██╗██╔╝
      ███████║██╔████╔██║ ╚███╔╝
      ██╔══██║██║╚██╔╝██║ ██╔██╗
      ██║  ██║██║ ╚═╝ ██║██╔╝ ██╗
      ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝
    """ + RESET)

    print(BR + BOLD + "       NETWORK CONFIG GENERATOR" + RESET)
    print(GRAY + "       PROFESSIONAL EDITION" + RESET)
    print(R + "       VERSION " + VERSION + RESET)
    line()


def status_panel():
    print(W + BOLD + "  SYSTEM INFORMATION" + RESET)
    print(f"  {GRAY}Developer  : {BR}AMX{RESET}")
    print(f"  {GRAY}Platform   : {W}TERMUX / LINUX{RESET}")
    print(f"  {GRAY}Engine     : {G}INITIALIZED{RESET}")
    print(f"  {GRAY}Date       : {W}{datetime.now().strftime('%Y-%m-%d')}{RESET}")
    line()


def option(number, title, subtitle=""):
    print(
        f"  {BR}[{number}]{RESET} "
        f"{W}{BOLD}{title}{RESET}"
    )
    if subtitle:
        print(f"      {GRAY}{subtitle}{RESET}")


def pause():
    input(f"\n{GRAY}  Press Enter to continue...{RESET}")


def loading(message):
    print()
    for i in range(1, 21):
        percent = i * 5
        bar = "█" * (i // 2) + "░" * (10 - i // 2)
        print(
            f"\r  {R}{bar}{RESET} "
            f"{W}{percent}% {GRAY}{message}{RESET}",
            end="",
            flush=True
        )
        time.sleep(0.035)
    print()


def submenu(title, description, items):
    while True:
        clear()
        header()

        print(f"\n  {BR}{title}{RESET}")
        print(f"  {GRAY}{description}{RESET}\n")
        line()

        for number, name, subtitle in items:
            option(number, name, subtitle)

        line()
        choice = input(f"\n  {BR}AMX {W}>> {RESET}").strip()

        if choice == "0":
            return

        selected = next(
            (item for item in items if item[0] == choice),
            None
        )

        if selected:
            clear()
            header()
            print(f"\n  {BR}{selected[1]}{RESET}")
            print(f"\n  {Y}This module is not connected yet.{RESET}")
            print(f"  {GRAY}No configuration was generated.{RESET}")
            pause()


def operator_menu(name):
    while True:
        clear()
        header()
        print(f"\n  {BR}{name} CONFIGURATION{RESET}\n")
        option("1", "RANDOM AUTHORIZED LINK", "Select one of 8 configured slots")
        option("2", "VIEW SLOT STATUS", "Show empty and filled slots")
        option("0", "BACK", "Return to operator center")

        choice = input(f"\n  {BR}AMX {W}>> {RESET}").strip()

        if choice == "0":
            return

        elif choice == "1":
            clear()
            header()
            run_operator(name)
            pause()

        elif choice == "2":
            import json
            from pathlib import Path
            data_file = Path(__file__).resolve().parent / "data" / "operator_links.json"
            try:
                data = json.loads(data_file.read_text(encoding="utf-8"))
                slots = data.get(name, [""] * 8)
            except Exception:
                slots = [""] * 8

            clear()
            header()
            print(f"\n  {BR}{name} SLOT STATUS{RESET}\n")
            for index, value in enumerate(slots, 1):
                status = "CONFIGURED" if isinstance(value, str) and value.strip() else "EMPTY"
                color = G if status == "CONFIGURED" else GRAY
                print(f"  [{index}] {color}{status}{RESET}")
            pause()

        else:
            print(f"\n  {R}Invalid option.{RESET}")
            time.sleep(1)


def run_screen(title, action, wait=True):
    clear()
    header()
    print(f"\n  {BR}{title}{RESET}\n")
    action()
    if wait:
        pause()


def config_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}CONFIGURATION CENTER{RESET}\n")
        option("1", "VIEW CONFIGS")
        option("2", "DELETE CONFIG")
        option("3", "SEARCH CONFIGS")
        option("4", "INSPECT CONFIG")
        option("5", "CONFIG HEALTH")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        actions = {
            "1": list_configs,
            "2": delete_config,
            "3": search_configs,
            "4": inspect_configs,
            "5": run_health_check,
        }
        if c == "0":
            return
        if c in actions:
            run_screen("CONFIGURATION", actions[c])
        else:
            print("Invalid option.")
            time.sleep(1)


def wireguard_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}WIREGUARD CENTER{RESET}\n")
        option("1", "BUILD CONFIG")
        option("2", "VIEW CONFIGS")
        option("3", "INSPECT CONFIGS")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("WIREGUARD BUILDER", build_wireguard)
        elif c == "2":
            run_screen("SAVED CONFIGS", list_configs)
        elif c == "3":
            run_screen("CONFIG INSPECTOR", inspect_configs)
        else:
            print("Invalid option.")
            time.sleep(1)


def operator_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}OPERATOR CENTER{RESET}\n")
        option("1", "IRANCELL")
        option("2", "HAMRAH AVAL")
        option("3", "RIGHTEL")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        names = {"1": "IRANCELL", "2": "HAMRAH AVAL", "3": "RIGHTEL"}
        if c == "0":
            return
        if c in names:
            select_operator(names[c])
            operator_menu(names[c])
        else:
            print("Invalid option.")
            time.sleep(1)


def log_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}SYSTEM LOG{RESET}\n")
        option("1", "VIEW LOGS")
        option("2", "CLEAR LOGS")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("RECENT LOGS", show_logs)
        elif c == "2":
            run_screen("CLEAR LOGS", clear_logs)
        else:
            print("Invalid option.")
            time.sleep(1)


def system_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}SYSTEM CENTER{RESET}\n")
        option("1", "AMX DASHBOARD")
        option("2", "SYSTEM INFORMATION")
        option("3", "SYSTEM LOG")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("AMX DASHBOARD", show_dashboard)
        elif c == "2":
            def info():
                print(f"  Version   : {VERSION}")
                print(f"  Developer : {AUTHOR}")
                print("  Platform  : Termux / Linux")
                print("  Server    : Not configured")
                print("  Network   : Not tested")
            run_screen("SYSTEM INFORMATION", info)
        elif c == "3":
            log_center()
        else:
            print("Invalid option.")
            time.sleep(1)


def advanced_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}ADVANCED MODULES{RESET}\n")
        option("1", "RANDOM CONFIG")
        option("2", "WARP ENGINE")
        option("3", "V2RAY / NEKOBOX")
        option("4", "ACTIVATION SYSTEM")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        titles = {
            "1": ("RANDOM CONFIG", "RANDOM PROFILE SELECTION"),
            "2": ("WARP ENGINE", "CLOUDFLARE WARP MODULE"),
            "3": ("CLIENT COMPATIBILITY", "V2RAY / NEKOBOX"),
            "4": ("ACTIVATION SYSTEM", "USER ACCESS MANAGEMENT"),
        }
        if c in titles:
            title, desc = titles[c]
            submenu(title, desc, [
                ("1", "OPEN MODULE", "Not connected yet"),
                ("0", "BACK", "Return"),
            ])
        else:
            print("Invalid option.")
            time.sleep(1)


def qr_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}QR CENTER{RESET}\n")
        option("1", "GENERATE QR", "Validate and save an authorized config")
        option("0", "BACK")
        choice = input(f"\n  {BR}AMX {W}>> {RESET}").strip()

        if choice == "0":
            return
        elif choice == "1":
            run_screen("AMX QR GENERATOR", generate_qr)
        else:
            print("Invalid option.")
            time.sleep(1)




def help_center():
    import textwrap

    clear()
    header()

    width = 72
    inner = width - 4

    sections = [
        ("AMX GENERATOR - COMPLETE USER GUIDE", [
            "Welcome to AMX GENERATOR.",
            "This guide explains the main menu, available tools and basic workflows.",
            "Read each section before using an unfamiliar feature."
        ]),
        ("01 - OPERATORS", [
            "Manage operator profiles and their local settings.",
            "Available profile labels: IRANCELL, HAMRAH AVAL and RIGHTEL.",
            "Operator profiles are local labels, not direct carrier integrations."
        ]),
        ("02 - CONFIG CENTER", [
            "View the configuration files saved on your device.",
            "Search configurations using their IDs or available information.",
            "Inspect configuration structure and review file details.",
            "Delete a file only after checking that it is the correct one.",
            "Health checks examine structure; they do not prove a live connection."
        ]),
        ("03 - WIREGUARD CENTER", [
            "Create and inspect local WireGuard configuration files.",
            "Enter your own authorized server details in the local builder.",
            "Keep private keys secret and never share them publicly."
        ]),
        ("04 - PROFILE MANAGER", [
            "Create and manage local profiles.",
            "Use profiles to organize your saved project information.",
            "Review profile details before making changes."
        ]),
        ("05 - IMPORT CENTER", [
            "Import supported local configuration files.",
            "The importer checks file format and basic structure.",
            "Invalid or unsupported files may be rejected.",
            "Only import files from sources you trust and are allowed to use."
        ]),
        ("06 - EXPORT CENTER", [
            "Export supported profile information as TXT or JSON.",
            "Choose the format requested by your workflow.",
            "Check the export folder after a successful export."
        ]),
        ("07 - QR CENTER", [
            "Create QR images from supported local configuration data.",
            "QR images may contain sensitive connection information.",
            "Do not publish or send private QR images to unknown people."
        ]),
        ("08 - BACKUP CENTER", [
            "Create backups of project data.",
            "Verify backups before relying on them.",
            "Store backup files somewhere private and secure.",
            "A backup may contain sensitive configuration information."
        ]),
        ("09 - SYSTEM CENTER", [
            "View the dashboard, system information and event logs.",
            "Use logs to review actions performed by the application.",
            "The dashboard reports local project information."
        ]),
        ("10 - ADVANCED MODULES", [
            "Open additional tools and advanced project sections.",
            "Some entries may be planned or limited depending on the version.",
            "A menu entry does not necessarily mean an external service is connected."
        ]),
        ("11 - HELP / GUIDE", [
            "You are viewing the complete AMX user guide.",
            "Press Enter at the bottom to return to the main menu."
        ]),
        ("COMMON WORKFLOW", [
            "Step 1: Open the relevant menu from the main screen.",
            "Step 2: Read the instructions displayed by that section.",
            "Step 3: Select a local file or enter authorized information.",
            "Step 4: Review the result and check the saved file location.",
            "Step 5: Keep backups of important project data."
        ]),
        ("SECURITY AND PRIVACY", [
            "Never share passwords, private keys or secret tokens.",
            "Do not upload private configuration files to public repositories.",
            "Only use servers and configuration data you are authorized to use.",
            "A valid file format does not guarantee that a server is online.",
            "Be careful when scanning QR codes from unknown sources."
        ]),
        ("TROUBLESHOOTING", [
            "If a menu fails, restart the program and review the error message.",
            "If an import fails, check the file extension and file contents.",
            "If a QR image is missing, check the QR output folder.",
            "If a backup fails, check available storage space and permissions.",
            "Keep the original files before applying major project updates."
        ]),
        ("PROJECT INFORMATION", [
            "PROJECT NAME : AMX GENERATOR",
            "CREATOR      : AMX",
            "PLATFORM     : TERMUX / PYTHON",
            "MODE         : LOCAL CONFIGURATION MANAGEMENT",
            "Thank you for using AMX GENERATOR."
        ])
    ]

    lines = []
    for title, items in sections:
        lines.append("")
        lines.append("  " + title)
        lines.append("  " + "-" * (inner - 4))
        for item in items:
            wrapped = textwrap.wrap(item, width=inner - 5) or [""]
            for part in wrapped:
                lines.append("  " + part)
        lines.append("")

    top = "+" + "=" * (width - 2) + "+"
    bottom = "+" + "=" * (width - 2) + "+"

    print(f"\n  {BR}{top}{RESET}")
    print(f"  {BR}|{RESET}{' AMX GENERATOR - HELP CENTER '.center(width-2)}{BR}|{RESET}")
    print(f"  {BR}{'+' + '-'*(width-2) + '+'}{RESET}")

    for line_text in lines:
        content = line_text[:inner].ljust(inner)
        print(f"  {BR}|{RESET} ", end="", flush=True)
        for ch in content:
            print(f"{GRAY}{ch}{RESET}", end="", flush=True)
            time.sleep(0.003)
        print(f" {BR}|{RESET}")

    print(f"  {BR}{bottom}{RESET}")
    input(f"\n  {BR}PRESS ENTER TO RETURN TO MAIN MENU{RESET} ")


def main_menu():
    while True:
        clear()
        header()
        status_panel()
        print(f"\n  {BR}{BOLD}MAIN MENU{RESET}\n")
        option("01", "OPERATORS", "IRANCELL / HAMRAH AVAL / RIGHTEL")
        option("02", "CONFIG CENTER", "View, delete, search, inspect, health")
        option("03", "WIREGUARD CENTER", "Build and inspect local configs")
        option("04", "PROFILE MANAGER", "Manage saved profiles")
        option("05", "IMPORT CENTER", "Import and validate files")
        option("06", "EXPORT CENTER", "Export profiles as TXT or JSON")
        option("07", "QR CENTER", "QR code tools")
        option("08", "BACKUP CENTER", "Create and verify backups")
        option("09", "SYSTEM CENTER", "Dashboard, information and logs")
        option("10", "ADVANCED MODULES", "Random / WARP / V2Ray / Activation")
        option("11", "HELP / GUIDE", "User guide and instructions")
        line()
        print(f"  {BR}[00]{RESET} {W}EXIT{RESET}")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        c = c.lstrip("0") or "0"

        if c == "0":
            clear()
            print(f"\n  {BR}AMX GENERATOR{RESET}")
            print(f"  {GRAY}Session closed. Goodbye!{RESET}\n")
            sys.exit(0)
        elif c == "1":
            operator_center()
        elif c == "2":
            config_center()
        elif c == "3":
            wireguard_center()
        elif c == "4":
            run_screen("PROFILE MANAGER", profile_menu, wait=False)
        elif c == "5":
            run_screen("IMPORT CENTER", import_menu, wait=False)
        elif c == "6":
            run_screen("EXPORT CENTER", export_menu, wait=False)
        elif c == "7":
            qr_center()
        elif c == "8":
            run_screen("BACKUP CENTER", backup_menu, wait=False)
        elif c == "9":
            system_center()
        elif c == "10":
            advanced_center()
        elif c == "11":
            help_center()
        else:
            print(f"\n  {R}Invalid option!{RESET}")
            time.sleep(1)


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n  {R}AMX stopped by user.{RESET}")
        sys.exit(0)
