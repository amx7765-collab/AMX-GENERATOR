import json
import secrets
import os
from pathlib import Path
from datetime import datetime
from system_logger import log_event

BASE = Path(__file__).resolve().parent
PROFILE_DIR = BASE / "profiles"

OPERATORS = ("IRANCELL", "HAMRAH AVAL", "RIGHTEL")

R = "\033[91m"
BR = "\033[1;31m"
W = "\033[97m"
G = "\033[92m"
Y = "\033[93m"
GRAY = "\033[90m"
RESET = "\033[0m"
BOLD = "\033[1m"


def clear():
    os.system("clear")


def line():
    print(f"{R}{'━' * 52}{RESET}")


def header():
    print(f"""
{BR}      █████╗ ███╗   ███╗██╗  ██╗
     ██╔══██╗████╗ ████║╚██╗██╔╝
     ███████║██╔████╔██║ ╚███╔╝
     ██╔══██║██║╚██╔╝██║ ██╔██╗
     ██║  ██║██║ ╚═╝ ██║██╔╝ ██╗
     ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝{RESET}
{W}          PROFILE MANAGEMENT CORE{RESET}
{GRAY}             AMX PROFESSIONAL{RESET}
""")


def operator_folder(operator):
    if operator not in OPERATORS:
        raise ValueError("Unknown operator")

    folder = PROFILE_DIR / operator.lower().replace(" ", "_")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def get_all_profiles():
    profiles = []

    for operator in OPERATORS:
        folder = operator_folder(operator)

        for path in folder.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                data["_path"] = path
                profiles.append(data)
            except (OSError, json.JSONDecodeError):
                continue

    return profiles


def create_profile(operator, name):
    if operator not in OPERATORS:
        print(f"{R}[ERROR] Unknown operator.{RESET}")
        return

    name = name.strip()

    if not name or len(name) > 40:
        print(f"{R}[ERROR] Name must be 1 to 40 characters.{RESET}")
        return

    profile_id = (
        datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_" + secrets.token_hex(3)
    )

    profile = {
        "id": profile_id,
        "name": name,
        "operator": operator,
        "created": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "READY_FOR_SERVER_SETUP"
    }

    folder = operator_folder(operator)
    path = folder / f"{profile_id}.json"

    path.write_text(
        json.dumps(profile, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    os.chmod(path, 0o600)

    log_event(
        "PROFILE_CREATED",
        f"ID={profile_id} NAME={name} OPERATOR={operator}"
    )

    print(f"\n{G}[SUCCESS] PROFILE CREATED{RESET}")
    print(f"  ID       : {W}{profile_id}{RESET}")
    print(f"  Operator : {W}{operator}{RESET}")
    print(f"  File     : {GRAY}{path}{RESET}")


def list_profiles():
    profiles = get_all_profiles()

    print(f"\n{BR}       SAVED PROFILE DATABASE{RESET}")
    line()

    if not profiles:
        print(f"\n  {Y}No profiles found.{RESET}")
        return

    for index, profile in enumerate(profiles, 1):
        print(f"\n  {BR}[{index:02}]{RESET} {W}{profile.get('name', 'Unnamed')}{RESET}")
        print(f"  ID       : {profile.get('id', 'Unknown')}")
        print(f"  Operator : {profile.get('operator', 'Unknown')}")
        print(f"  Created  : {profile.get('created', 'Unknown')}")
        print(f"  Status   : {G}{profile.get('status', 'Unknown')}{RESET}")
        line()

    print(f"\n  TOTAL PROFILES: {W}{len(profiles)}{RESET}")


def choose_operator():
    try:
        from settings_manager import load_settings
        selected = load_settings().get("selected_operator")
    except Exception:
        selected = None

    print(f"\n{BR}  SELECT OPERATOR{RESET}\n")

    for i, operator in enumerate(OPERATORS, 1):
        mark = f"{G} [SELECTED]{RESET}" if operator == selected else ""
        print(f"  [{i}] {W}{operator}{RESET}{mark}")

    choice = input(f"\n  {BR}AMX >> {RESET}").strip()

    if choice not in ("1", "2", "3"):
        print(f"{R}Invalid selection.{RESET}")
        return None

    return OPERATORS[int(choice) - 1]


def dashboard():
    profiles = get_all_profiles()
    selected = "Not selected"

    try:
        from settings_manager import load_settings
        selected = load_settings().get("selected_operator") or "Not selected"
    except Exception:
        pass

    print(f"\n  {W}SYSTEM STATUS{RESET}")
    line()
    print(f"  ENGINE       : {G}ONLINE{RESET}")
    print(f"  PROFILES     : {W}{len(profiles)}{RESET}")
    print(f"  ACTIVE OP    : {Y}{selected}{RESET}")
    print(f"  DATABASE     : {G}READY{RESET}")
    line()

    print(f"\n  {W}OPERATOR DATABASE{RESET}")
    for operator in OPERATORS:
        count = sum(1 for p in profiles if p.get("operator") == operator)
        print(f"  {R}●{RESET} {operator:<15} {W}{count} PROFILE(S){RESET}")


def profile_menu():
    while True:
        clear()
        header()
        dashboard()

        print(f"\n  {BR}PROFILE CONTROL{RESET}")
        line()
        print(f"  {W}[1]{RESET} CREATE NEW PROFILE")
        print(f"  {W}[2]{RESET} VIEW ALL PROFILES")
        print(f"  {W}[3]{RESET} CREATE FOR SELECTED OPERATOR")
        print(f"  {W}[0]{RESET} BACK TO MAIN MENU")
        line()

        choice = input(f"\n  {BR}AMX {W}>> {RESET}").strip()

        if choice == "1":
            operator = choose_operator()
            if operator:
                name = input(f"\n  {BR}PROFILE NAME >> {RESET}")
                create_profile(operator, name)
            input(f"\n  {GRAY}Press Enter to continue...{RESET}")

        elif choice == "2":
            clear()
            header()
            list_profiles()
            input(f"\n  {GRAY}Press Enter to continue...{RESET}")

        elif choice == "3":
            try:
                from settings_manager import load_settings
                operator = load_settings().get("selected_operator")
            except Exception:
                operator = None

            if operator not in OPERATORS:
                print(f"\n{Y}No operator selected in settings.{RESET}")
            else:
                name = input(f"\n  {BR}PROFILE NAME >> {RESET}")
                create_profile(operator, name)

            input(f"\n  {GRAY}Press Enter to continue...{RESET}")

        elif choice == "0":
            break

        else:
            print(f"\n{R}Invalid option.{RESET}")
            input("Press Enter...")


if __name__ == "__main__":
    profile_menu()
