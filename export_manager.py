import json
from pathlib import Path
from datetime import datetime
from system_logger import log_event

BASE = Path(__file__).resolve().parent
PROFILE_DIR = BASE / "profiles"
EXPORT_DIR = BASE / "exports"
DATA_DIR = BASE / "data"
HISTORY_FILE = DATA_DIR / "export_history.json"

OPERATORS = ("irancell", "hamrah_aval", "rightel")


def get_profiles():
    result = []

    for operator in OPERATORS:
        folder = PROFILE_DIR / operator
        if not folder.exists():
            continue

        for path in folder.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                result.append(data)
            except (OSError, json.JSONDecodeError):
                continue

    return result


def load_history():
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_history(history):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(history, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


def record_export(profile, fmt, path):
    history = load_history()

    history.append({
        "profile_id": profile.get("id", "unknown"),
        "profile_name": profile.get("name", "Unknown"),
        "operator": profile.get("operator", "Unknown"),
        "format": "JSON" if fmt == "1" else "TXT",
        "file": str(path),
        "exported_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    })

    save_history(history)


def show_history():
    history = load_history()

    print("\n========== AMX EXPORT HISTORY ==========\n")

    if not history:
        print("No export history found.")
        return

    for i, item in enumerate(reversed(history), 1):
        print(f"[{i}] {item.get('profile_name')} "
              f"- {item.get('operator')}")
        print(f"    Format : {item.get('format')}")
        print(f"    Date   : {item.get('exported_at')}")
        print(f"    File   : {item.get('file')}")
        print("----------------------------------------")

    print(f"Total exports: {len(history)}")


def export_profile(profile, fmt):
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    profile_id = str(profile.get("id", "unknown"))
    safe_id = "".join(
        c for c in profile_id
        if c.isalnum() or c in "_-"
    ) or "unknown"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if fmt == "1":
        path = EXPORT_DIR / f"{safe_id}_{timestamp}.json"
        path.write_text(
            json.dumps(profile, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

    elif fmt == "2":
        path = EXPORT_DIR / f"{safe_id}_{timestamp}.txt"
        content = (
            "AMX PROFILE\n"
            f"ID: {profile.get('id')}\n"
            f"Name: {profile.get('name')}\n"
            f"Operator: {profile.get('operator')}\n"
            f"Created: {profile.get('created')}\n"
            f"Status: {profile.get('status')}\n"
        )
        path.write_text(content, encoding="utf-8")

    else:
        print("[ERROR] Invalid format.")
        return

    record_export(profile, fmt, path)
    log_event(
        "PROFILE_EXPORT",
        f"ID={profile_id} FORMAT={'JSON' if fmt == '1' else 'TXT'} FILE={path.name}"
    )

    print("\n[SUCCESS] EXPORT CREATED")
    print("File:", path)
    print("[SUCCESS] HISTORY UPDATED")


def export_menu():
    while True:
        print("\n========== AMX EXPORT CENTER ==========")
        print("[1] Export profile")
        print("[2] View export history")
        print("[0] Back")

        action = input("\nAMX EXPORT > ").strip()

        if action == "0":
            return

        elif action == "2":
            show_history()
            input("\nPress Enter to continue...")
            continue

        elif action != "1":
            print("[ERROR] Invalid selection.")
            continue

        profiles = get_profiles()

        if not profiles:
            print("No profiles available.")
            continue

        for i, profile in enumerate(profiles, 1):
            print(f"[{i}] {profile.get('name')} "
                  f"- {profile.get('operator')}")

        choice = input("\nSelect profile number: ").strip()

        if not choice.isdigit():
            print("[ERROR] Invalid selection.")
            continue

        index = int(choice) - 1

        if index < 0 or index >= len(profiles):
            print("[ERROR] Profile not found.")
            continue

        print("\n[1] JSON")
        print("[2] TXT")

        fmt = input("Export format: ").strip()
        export_profile(profiles[index], fmt)
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    export_menu()
