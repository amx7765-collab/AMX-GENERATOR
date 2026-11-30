from pathlib import Path
from datetime import datetime
import shutil
import re
import json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "operator_center.py"
BACKUP = ROOT / "backups"
BACKUP.mkdir(exist_ok=True)

if not TARGET.exists():
    raise SystemExit("[ERROR] operator_center.py not found")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_file = BACKUP / f"operator_center_{stamp}.py"
shutil.copy2(TARGET, backup_file)

source = TARGET.read_text(encoding="utf-8")

new_source = r'''
import json
import random
import time
import re
import ipaddress
import hashlib
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit
import qrcode

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "operator_links.json"
QR_DIR = BASE / "qr"
LOG_FILE = BASE / "data" / "qr_activity.log"

QR_DIR.mkdir(exist_ok=True)
DATA_FILE.parent.mkdir(exist_ok=True)

RED = "\033[91m"
YELLOW = "\033[93m"
GRAY = "\033[90m"
WHITE = "\033[97m"
GREEN = "\033[92m"
RESET = "\033[0m"

OPERATORS = ("IRANCELL", "HAMRAH AVAL", "RIGHTEL")
MAX_LINK_LENGTH = 2048


def load_links():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    except (OSError, json.JSONDecodeError):
        data = {}

    for operator in OPERATORS:
        values = data.get(operator, [])
        if not isinstance(values, list):
            values = []
        data[operator] = (values + [""] * 8)[:8]

    DATA_FILE.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )
    return data


def validate_url(link):
    if not isinstance(link, str):
        return False, "URL must be text"

    link = link.strip()

    if not link:
        return False, "URL is empty"

    if len(link) > MAX_LINK_LENGTH:
        return False, "URL exceeds maximum length"

    if any(ord(ch) < 32 or ord(ch) == 127 for ch in link):
        return False, "Control characters are not allowed"

    try:
        parsed = urlsplit(link)

        if parsed.scheme not in ("https", "http"):
            return False, "Only HTTP and HTTPS URLs are supported"

        if not parsed.hostname:
            return False, "Hostname is missing"

        if parsed.username or parsed.password:
            return False, "URLs containing embedded credentials are rejected"

        hostname = parsed.hostname

        try:
            ipaddress.ip_address(hostname)
        except ValueError:
            if (
                len(hostname) > 253
                or not re.fullmatch(
                    r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)(?:\.(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?))*",
                    hostname
                )
            ):
                return False, "Invalid hostname"

        if parsed.port is not None and not 1 <= parsed.port <= 65535:
            return False, "Invalid port"

        return True, "OK"

    except ValueError:
        return False, "Malformed URL"


def log_event(operator, filename, status):
    LOG_FILE.parent.mkdir(exist_ok=True)

    record = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "operator": operator,
        "file": filename,
        "status": status
    }

    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def show_link_box(link):
    width = 50
    border = "━" * (width + 2)
    value = str(link)
    lines = [
        value[i:i + width]
        for i in range(0, len(value), width)
    ] or [""]

    print(f"\n{YELLOW}┏{border}┓{RESET}")
    print(
        f"{YELLOW}┃{RESET} "
        f"{GREEN}{'AMX CONFIG LINK':^{width}}{RESET} "
        f"{YELLOW}┃{RESET}"
    )

    for line in lines:
        print(
            f"{YELLOW}┃{RESET} "
            f"{RED}{line:<{width}}{RESET} "
            f"{YELLOW}┃{RESET}"
        )

    print(f"{YELLOW}┗{border}┛{RESET}")
    print(f"{GRAY}[INFO] Length: {len(value)} characters{RESET}")


def amx_loading_effect():
    stages = [
        "INITIALIZING AMX ENGINE",
        "CHECKING LOCAL DATA",
        "VALIDATING URL STRUCTURE",
        "GENERATING QR DATA",
        "FINALIZING DISPLAY"
    ]

    print(f"\n{RED}AMX DISPLAY ENGINE{RESET}")
    print(f"{YELLOW}┏{'━' * 46}┓{RESET}")

    for index, stage in enumerate(stages, 1):
        print(f"\n{GRAY}[{index}/5] {stage}{RESET}")

        for percent in range(0, 101, 5):
            filled = percent // 5
            bar = "█" * filled + "░" * (20 - filled)

            print(
                f"\r{RED}{bar}{RESET} "
                f"{YELLOW}{percent:3d}%{RESET}",
                end="",
                flush=True
            )
            time.sleep(0.29)

        print()

    print(f"{YELLOW}┗{'━' * 46}┛{RESET}")


def create_link_qr(link, operator="LOCAL"):
    valid, reason = validate_url(link)

    if not valid:
        raise ValueError(reason)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"AMX_{stamp}.png"
    path = QR_DIR / filename

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(link.strip())
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    image.save(path)
    path.chmod(0o600)

    log_event(operator, filename, "QR_CREATED")

    print(f"\n{GREEN}[QR CREATED]{RESET} {path}")
    print(f"{GRAY}[PERMISSIONS] 600{RESET}")

    return path


def print_qr_terminal(path):
    try:
        from PIL import Image

        image = Image.open(path).convert("1")
        width, height = image.size

        if width < 100 or height < 100:
            print("[WARNING] QR image resolution is low.")

        # Preview only; the original PNG remains unchanged.
        target_width = 40
        target_height = 40
        image = image.resize((target_width, target_height))

        print(f"\n{WHITE}AMX QR PREVIEW{RESET}")

        for y in range(0, target_height, 2):
            row = ""

            for x in range(target_width):
                top = image.getpixel((x, y))
                bottom = image.getpixel((x, y + 1))

                if top == 0 and bottom == 0:
                    row += "█"
                elif top == 0:
                    row += "▀"
                elif bottom == 0:
                    row += "▄"
                else:
                    row += " "

            print(row)

        print(f"\n{GRAY}Original image: {path}{RESET}")

    except Exception as error:
        print(f"{RED}[QR PREVIEW ERROR] {error}{RESET}")


def run_operator(operator):
    if operator not in OPERATORS:
        print(f"{RED}[ERROR] Unknown operator.{RESET}")
        return

    data = load_links()

    available = []
    for item in data[operator]:
        if not isinstance(item, str):
            continue

        candidate = item.strip()
        valid, _ = validate_url(candidate)

        if valid and candidate not in available:
            available.append(candidate)

    print(f"\n{RED}AMX OPERATOR CENTER{RESET}")
    print(f"{GRAY}Selected: {operator}{RESET}")

    if not available:
        print(f"\n{YELLOW}[EMPTY] No valid authorized URLs configured.{RESET}")
        print("The 8 local slots are available in data/operator_links.json.")
        return

    selected = random.choice(available)

    valid, reason = validate_url(selected)
    if not valid:
        print(f"{RED}[REJECTED] {reason}{RESET}")
        return

    try:
        amx_loading_effect()
        show_link_box(selected)

        qr_path = create_link_qr(selected, operator)
        print_qr_terminal(qr_path)

    except (OSError, ValueError, Exception) as error:
        print(f"\n{RED}[ERROR] Operation failed: {error}{RESET}")
        log_event(operator, "-", "ERROR")


def main():
    print("1. IRANCELL")
    print("2. HAMRAH AVAL")
    print("3. RIGHTEL")

    choice = input("Select operator: ").strip()

    mapping = {
        "1": OPERATORS[0],
        "2": OPERATORS[1],
        "3": OPERATORS[2]
    }

    if choice in mapping:
        run_operator(mapping[choice])
    else:
        print("[ERROR] Invalid selection.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAMX stopped by user.")
'''

# Preserve the previous public functions and menu integration.
TARGET.write_text(new_source.lstrip(), encoding="utf-8")

print("[OK] operator_center.py upgraded.")
print("[BACKUP]", backup_file)
