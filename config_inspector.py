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
