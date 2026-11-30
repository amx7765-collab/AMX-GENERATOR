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
