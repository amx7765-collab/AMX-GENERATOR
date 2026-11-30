from pathlib import Path
from datetime import datetime
import shutil
import py_compile

BASE = Path(__file__).resolve().parent
FILES = [
    "config_manager.py",
    "config_validator.py",
    "config_inspector.py",
    "search_manager.py",
    "import_manager.py",
]

backup = BASE / "backups" / (
    "config_center_" + datetime.now().strftime("%Y%m%d_%H%M%S")
)
backup.mkdir(parents=True, exist_ok=True)

for name in FILES:
    source = BASE / name
    if not source.is_file():
        raise SystemExit("Missing file: " + name)
    shutil.copy2(source, backup / name)

code = {}

code["config_validator.py"] = r'''
import re

MAX_CONFIG_SIZE = 10000

def validate_config(config):
    config = config.strip()

    if not config:
        return False, "Configuration is empty."

    if len(config) > MAX_CONFIG_SIZE:
        return False, "Configuration is too large."

    if config.startswith("wireguard://"):
        if len(config) < 30 or any(c.isspace() for c in config):
            return False, "WireGuard URI format appears incomplete."
        return True, "WireGuard URI structure detected."

    sections = {}
    current = None

    for raw in config.splitlines():
        line = raw.strip()

        if not line or line.startswith(("#", ";")):
            continue

        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].strip().lower()
            sections.setdefault(current, {})
            continue

        if "=" in line and current:
            key, value = line.split("=", 1)
            sections[current][key.strip().lower()] = value.strip()

    if "interface" not in sections:
        return False, "Missing section: [Interface]"

    if "peer" not in sections:
        return False, "Missing section: [Peer]"

    required = {
        "interface": ("privatekey", "address"),
        "peer": ("publickey", "endpoint", "allowedips"),
    }

    for section, fields in required.items():
        for field in fields:
            if not sections[section].get(field):
                return False, f"Missing or empty field: {field}"

    endpoint = sections["peer"]["endpoint"]
    if ":" not in endpoint:
        return False, "Endpoint format appears incomplete."

    return True, "WireGuard configuration structure is valid."
'''

code["config_manager.py"] = r'''
from pathlib import Path
from datetime import datetime
from system_logger import log_event

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"
QR_DIR = BASE / "qr"

CONFIG_DIR.mkdir(parents=True, exist_ok=True)
QR_DIR.mkdir(parents=True, exist_ok=True)

def get_configs():
    return sorted(
        CONFIG_DIR.glob("*.conf"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

def list_configs():
    files = get_configs()
    print("\n========== AMX CONFIGS ==========\n")

    if not files:
        print("No configurations found.")
        return

    for i, file in enumerate(files, 1):
        try:
            content = file.read_text(encoding="utf-8")
            size = file.stat().st_size
            date = datetime.fromtimestamp(
                file.stat().st_mtime
            ).strftime("%Y-%m-%d %H:%M")

            if content.strip().startswith("wireguard://"):
                kind = "WireGuard URI"
            elif "[Interface]" in content and "[Peer]" in content:
                kind = "WireGuard"
            else:
                kind = "Custom / Unknown"

            print(f"[{i}] {file.stem}")
            print(f"    Type: {kind}")
            print(f"    Size: {size} bytes")
            print(f"    Modified: {date}\n")
        except OSError:
            print(f"[{i}] {file.stem} - READ ERROR")

def delete_config():
    files = get_configs()

    if not files:
        print("No configurations to delete.")
        return

    list_configs()
    choice = input("Select config number: ").strip()

    if not choice.isdigit():
        print("Invalid selection.")
        return

    index = int(choice) - 1
    if not 0 <= index < len(files):
        print("Config not found.")
        return

    target = files[index]
    confirm = input(
        f"Type DELETE {target.stem} to confirm: "
    ).strip()

    if confirm != f"DELETE {target.stem}":
        print("Cancelled.")
        return

    try:
        target.unlink()
        qr_file = QR_DIR / f"{target.stem}.png"
        if qr_file.is_file():
            qr_file.unlink()

        log_event("CONFIG_DELETED", f"ID={target.stem}")
        print("Configuration deleted.")
    except OSError as error:
        print("Delete failed:", error)
'''

code["config_inspector.py"] = r'''
from pathlib import Path
from datetime import datetime
import re

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"

SECRET_FIELDS = {
    "privatekey", "presharedkey", "password",
    "token", "secret", "authorization"
}

def inspect_configs():
    files = sorted(
        CONFIG_DIR.glob("*.conf"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not files:
        print("No configurations found.")
        return

    for i, file in enumerate(files, 1):
        print(f"[{i}] {file.stem}")

    choice = input("Select config number: ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(files):
        print("Invalid selection.")
        return

    target = files[int(choice) - 1]

    try:
        content = target.read_text(encoding="utf-8")
        stat = target.stat()
    except OSError as error:
        print("Cannot read file:", error)
        return

    print("\n========== CONFIG INSPECTOR ==========")
    print("ID:", target.stem)
    print("Size:", stat.st_size, "bytes")
    print("Modified:", datetime.fromtimestamp(
        stat.st_mtime
    ).strftime("%Y-%m-%d %H:%M:%S"))

    if content.strip().startswith("wireguard://"):
        print("Type: WireGuard URI")
        print("URI contents: [HIDDEN]")
        return

    print("Type: WireGuard / Custom")
    print("\nFields:")

    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";", "[")):
            continue

        match = re.match(r"([^=]+)=(.*)", stripped)
        if not match:
            continue

        key = match.group(1).strip()
        value = match.group(2).strip()

        if key.lower() in SECRET_FIELDS:
            value = "[HIDDEN]"
        elif key.lower() not in {
            "address", "allowedips", "endpoint", "dns"
        }:
            value = "[VALUE HIDDEN]"

        print(f"  {key}: {value}")

if __name__ == "__main__":
    inspect_configs()
'''

code["search_manager.py"] = r'''
from pathlib import Path
from config_validator import validate_config

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"

def search_configs():
    files = sorted(CONFIG_DIR.glob("*.conf"), reverse=True)

    print("\n========== AMX CONFIG SEARCH ==========")
    query = input(
        "Search ID, type, or status (WireGuard/valid/invalid): "
    ).strip().lower()

    if not query:
        print("Empty search.")
        return

    found = []

    for file in files:
        try:
            content = file.read_text(encoding="utf-8")
            valid, _ = validate_config(content)
        except (OSError, UnicodeError):
            continue

        kind = (
            "wireguard"
            if content.strip().startswith("wireguard://")
            or "[interface]" in content.lower()
            else "custom"
        )
        status = "valid" if valid else "invalid"

        if (
            query in file.stem.lower()
            or query == kind
            or query == status
        ):
            found.append((file, status, kind))

    if not found:
        print("No matching configurations.")
        return

    print(f"\nFound: {len(found)}")
    for file, status, kind in found:
        print(
            f"[{status.upper()}] {file.stem} | "
            f"{kind} | {file.stat().st_size} bytes"
        )

if __name__ == "__main__":
    search_configs()
'''

code["import_manager.py"] = r'''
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
'''

for name, content in code.items():
    (BASE / name).write_text(content.lstrip(), encoding="utf-8")
    print("[UPDATED]", name)

for name in FILES:
    py_compile.compile(str(BASE / name), doraise=True)

print("\n[OK] ALL FIVE MODULES COMPILED")
print("[BACKUP]", backup)
print("[NOTE] Validator checks structure, not live connectivity or cryptographic validity.")
