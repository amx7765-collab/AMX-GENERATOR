import json
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent

CONFIG_DIR = BASE / "configs"
QR_DIR = BASE / "qr"
PROFILE_DIR = BASE / "profiles"
SETTINGS_FILE = BASE / "data" / "settings.json"

OPERATORS = ("irancell", "hamrah_aval", "rightel")


def count_files(folder, pattern):
    if not folder.exists():
        return 0
    return len(list(folder.glob(pattern)))


def count_profiles():
    total = 0
    for operator in OPERATORS:
        folder = PROFILE_DIR / operator
        total += count_files(folder, "*.json")
    return total


def selected_operator():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return data.get("selected_operator") or "NOT SELECTED"
    except (OSError, json.JSONDecodeError):
        return "NOT SELECTED"


def show_dashboard():
    configs = count_files(CONFIG_DIR, "*.conf")
    qrs = count_files(QR_DIR, "*.png")
    profiles = count_profiles()
    operator = selected_operator()

    print("\033[91m")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("             AMX CONTROL CENTER")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("\033[0m")

    print(f"  DATE             : {datetime.now():%Y-%m-%d %H:%M}")
    print("  ENGINE           : LOCAL MODULES READY")
    print("  SERVER           : NOT CONFIGURED")
    print("  NETWORK STATUS   : NOT TESTED")

    print("\033[91m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  STORAGE OVERVIEW")
    print(f"  CONFIG FILES     : {configs}")
    print(f"  QR IMAGES        : {qrs}")
    print(f"  SAVED PROFILES   : {profiles}")
    print(f"  SELECTED OPERATOR: {operator}")

    print("\033[91m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")
    print("  OPERATOR SUMMARY")

    for folder, name in zip(
        OPERATORS,
        ("IRANCELL", "HAMRAH AVAL", "RIGHTEL")
    ):
        total = count_files(PROFILE_DIR / folder, "*.json")
        print(f"  {name:<15}: {total} PROFILE(S)")

    print("\033[91m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m")


if __name__ == "__main__":
    show_dashboard()
