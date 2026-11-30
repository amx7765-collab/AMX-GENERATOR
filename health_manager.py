from pathlib import Path
from datetime import datetime
from config_validator import validate_config
from system_logger import log_event

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"
REPORT_DIR = BASE / "data"

def run_health_check():
    files = sorted(CONFIG_DIR.glob("*.conf"))
    results = []

    print("\n========== AMX CONFIG HEALTH ==========")

    for file in files:
        try:
            content = file.read_text(encoding="utf-8")
            valid, message = validate_config(content)
            status = "VALID" if valid else "INVALID"
        except OSError:
            status, message = "ERROR", "Cannot read file."

        results.append((file.name, status, message))
        print(f"[{status}] {file.name} - {message}")

    REPORT_DIR.mkdir(exist_ok=True)
    report = REPORT_DIR / "health_report.txt"

    with report.open("w", encoding="utf-8") as f:
        f.write(f"AMX HEALTH REPORT\n{datetime.now()}\n\n")
        for name, status, message in results:
            f.write(f"{status} | {name} | {message}\n")

    log_event("HEALTH_CHECK", f"FILES={len(files)}")
    print(f"\nReport saved: {report}")
    print(f"Total: {len(files)} | Valid: {sum(x[1] == 'VALID' for x in results)} | Invalid: {sum(x[1] == 'INVALID' for x in results)}")

if __name__ == "__main__":
    run_health_check()
