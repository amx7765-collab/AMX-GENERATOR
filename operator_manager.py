from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)

PROFILE_FILE = DATA / "operators.json"

DEFAULTS = {
    "IRANCELL": {
        "enabled": True,
        "description": "Irancell profile"
    },
    "HAMRAH AVAL": {
        "enabled": True,
        "description": "Hamrah Aval profile"
    },
    "RIGHTEL": {
        "enabled": True,
        "description": "Rightel profile"
    }
}


def load_profiles():
    if not PROFILE_FILE.exists():
        save_profiles(DEFAULTS)
        return DEFAULTS

    try:
        return json.loads(
            PROFILE_FILE.read_text(encoding="utf-8")
        )
    except (json.JSONDecodeError, OSError):
        print("[WARNING] Profile file invalid. Using defaults.")
        return DEFAULTS


def save_profiles(profiles):
    PROFILE_FILE.write_text(
        json.dumps(profiles, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


def show_operators():
    profiles = load_profiles()

    print("\n========== AMX OPERATORS ==========\n")

    for index, (name, info) in enumerate(profiles.items(), 1):
        status = "ENABLED" if info.get("enabled") else "DISABLED"
        print(f"[{index}] {name} - {status}")
        print(f"    {info.get('description', '')}\n")


if __name__ == "__main__":
    show_operators()
