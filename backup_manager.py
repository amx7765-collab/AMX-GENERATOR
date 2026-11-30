import zipfile
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
BACKUP_DIR = BASE / "backups"

INCLUDE = (
    "data", "profiles", "configs", "qr", "exports",
    "config.py", "config_manager.py", "profile_manager.py",
    "export_manager.py", "system_logger.py", "settings_manager.py",
    "operator_manager.py", "dashboard.py", "qr_generator.py",
    "config_validator.py"
)

EXCLUDE = {"__pycache__", ".git", "backups"}

def create_backup():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = BACKUP_DIR / f"AMX_BACKUP_{stamp}.zip"

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for item in INCLUDE:
            source = BASE / item
            if not source.exists():
                continue
            files = [source] if source.is_file() else source.rglob("*")
            for file in files:
                if file.is_file() and not any(p in EXCLUDE for p in file.parts):
                    archive.write(file, file.relative_to(BASE))

    print(f"\n[SUCCESS] BACKUP CREATED\nFile: {target}")
    print(f"Size: {target.stat().st_size} bytes")

def list_backups():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(BACKUP_DIR.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        print("\nNo backups found.")
        return
    for i, file in enumerate(files, 1):
        print(f"[{i}] {file.name} ({file.stat().st_size} bytes)")

def verify_backup():
    files = sorted(BACKUP_DIR.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        print("\nNo backups to verify.")
        return
    list_backups()
    try:
        number = int(input("\nBackup number: "))
        target = files[number - 1]
        with zipfile.ZipFile(target, "r") as archive:
            bad = archive.testzip()
        print("\n[SUCCESS] BACKUP VALID" if bad is None else f"\n[ERROR] Damaged file: {bad}")
    except (ValueError, IndexError):
        print("\nInvalid selection.")
    except zipfile.BadZipFile:
        print("\n[ERROR] Invalid ZIP archive.")

def backup_menu():
    while True:
        print("\n========== AMX BACKUP CENTER ==========")
        print("[1] CREATE BACKUP")
        print("[2] LIST BACKUPS")
        print("[3] VERIFY BACKUP")
        print("[0] BACK")
        choice = input("\nAMX > ").strip()
        if choice == "1":
            create_backup()
        elif choice == "2":
            list_backups()
        elif choice == "3":
            verify_backup()
        elif choice == "0":
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    backup_menu()
