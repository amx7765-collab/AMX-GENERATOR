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
