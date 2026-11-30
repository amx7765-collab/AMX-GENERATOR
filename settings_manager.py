import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)

SETTINGS_FILE = DATA / "settings.json"

DEFAULTS = {
    "selected_operator": None
}


def load_settings():
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULTS)
        return DEFAULTS.copy()

    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return DEFAULTS.copy()
        return {**DEFAULTS, **data}
    except (OSError, json.JSONDecodeError):
        return DEFAULTS.copy()


def save_settings(settings):
    SETTINGS_FILE.write_text(
        json.dumps(settings, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


def select_operator(name):
    allowed = ("IRANCELL", "HAMRAH AVAL", "RIGHTEL")

    if name not in allowed:
        print("[ERROR] Unknown operator.")
        return

    settings = load_settings()
    settings["selected_operator"] = name
    save_settings(settings)
    print(f"[SUCCESS] Selected operator: {name}")


def show_selected_operator():
    name = load_settings().get("selected_operator")
    print("Selected operator:", name or "Not selected")


if __name__ == "__main__":
    show_selected_operator()
