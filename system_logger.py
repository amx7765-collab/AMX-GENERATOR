from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
LOG_FILE = DATA_DIR / "system.log"


def log_event(event, details=""):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().astimezone().strftime(
        "%Y-%m-%d %H:%M:%S %z"
    )

    safe_event = str(event).replace("\n", " ")
    safe_details = str(details).replace("\n", " ")

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(
            f"[{timestamp}] [{safe_event}] {safe_details}\n"
        )


def show_logs(limit=30):
    print("\n========== AMX SYSTEM LOG ==========\n")

    if not LOG_FILE.exists():
        print("No system logs found.")
        return

    lines = LOG_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    if not lines:
        print("No system logs found.")
        return

    for line in lines[-limit:]:
        print(line)

    print("\nTotal events:", len(lines))


def clear_logs():
    if not LOG_FILE.exists():
        print("No log file exists.")
        return

    confirm = input("Clear all system logs? (yes/no): ").strip().lower()

    if confirm == "yes":
        LOG_FILE.write_text("", encoding="utf-8")
        print("[SUCCESS] Logs cleared.")
    else:
        print("[CANCELLED] Logs preserved.")


if __name__ == "__main__":
    log_event("SYSTEM_TEST", "System logger initialized")
    show_logs()
