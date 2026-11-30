from pathlib import Path
from datetime import datetime
import secrets

from config_validator import validate_config
from system_logger import log_event

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"
MAX_IMPORT_SIZE = 10000

def import_config():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    raw_path = input("\nConfig file path: ").strip()
    source = Path(raw_path).expanduser()

    if not source.is_file():
        print("[ERROR] File not found.")
        return

    if source.suffix.lower() not in (".conf", ".txt"):
        print("[ERROR] Only .conf and .txt files are supported.")
        return

    try:
        if source.stat().st_size > MAX_IMPORT_SIZE:
            print("[ERROR] File is too large.")
            return

        content = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print("[ERROR] Cannot read file:", error)
        return

    valid, message = validate_config(content)
    if not valid:
        print("[INVALID]", message)
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    config_id = f"{stamp}_{secrets.token_hex(3)}"
    target = CONFIG_DIR / f"{config_id}.conf"

    try:
        with target.open("x", encoding="utf-8") as f:
            f.write(content.strip() + "\n")
        target.chmod(0o600)
    except OSError as error:
        print("[ERROR] Cannot save config:", error)
        return

    log_event("CONFIG_IMPORTED", f"ID={config_id}")
    print("\n[SUCCESS] CONFIG IMPORTED")
    print("ID:", config_id)
    print("File:", target)
    print("Validation:", message)

def import_menu():
    while True:
        print("\n========== AMX IMPORT CENTER ==========")
        print("[1] IMPORT CONFIG FILE")
        print("[0] BACK")
        choice = input("\nAMX > ").strip()

        if choice == "1":
            import_config()
        elif choice == "0":
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    import_menu()
