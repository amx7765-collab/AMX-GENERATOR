def validate_url(link):
    import re
    from urllib.parse import urlsplit

    if not isinstance(link, str):
        return False, "URL must be text"

    link = link.strip()

    if not link:
        return False, "URL is empty"

    if len(link) > 2048:
        return False, "URL is too long"

    if any(ord(ch) < 32 or ord(ch) == 127 for ch in link):
        return False, "Invalid control character"

    try:
        parsed = urlsplit(link)

        if parsed.scheme not in ("http", "https"):
            return False, "Only HTTP and HTTPS are supported"

        if not parsed.hostname:
            return False, "Missing hostname"

        if parsed.username or parsed.password:
            return False, "Embedded credentials are not allowed"

        if parsed.port is not None and not 1 <= parsed.port <= 65535:
            return False, "Invalid port"

        hostname = parsed.hostname

        if not re.fullmatch(
            r"[A-Za-z0-9.-]+",
            hostname
        ):
            return False, "Invalid hostname"

        if ".." in hostname:
            return False, "Invalid hostname"

        return True, "OK"

    except ValueError:
        return False, "Malformed URL"


import json
import random
import time
from pathlib import Path
from datetime import datetime
import qrcode

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "operator_links.json"
QR_DIR = BASE / "qr"
QR_DIR.mkdir(exist_ok=True)

RED = "\033[91m"
YELLOW = "\033[93m"
GRAY = "\033[90m"
WHITE = "\033[97m"
GREEN = "\033[92m"
RESET = "\033[0m"

OPERATORS = ("IRANCELL", "HAMRAH AVAL", "RIGHTEL")


def load_links():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}

    for operator in OPERATORS:
        values = data.get(operator, [])
        if not isinstance(values, list):
            values = []
        data[operator] = (values + [""] * 8)[:8]

    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )
    return data




def amx_loading_effect():
    stages = [
        "INITIALIZING AMX ENGINE",
        "CHECKING OPERATOR PROFILE",
        "PREPARING AUTHORIZED LINK",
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
            time.sleep(0.31)
        print()

    print(f"{YELLOW}┗{'━' * 46}┛{RESET}")

def show_link_box(link):
    width = 50
    border = "━" * (width + 2)
    value = str(link)
    lines = [value[i:i + width] for i in range(0, len(value), width)] or [""]

    print(f"\n{YELLOW}┏{border}┓{RESET}")
    print(f"{YELLOW}┃{RESET} {GREEN}{'AMX CONFIG LINK':^{width}}{RESET} {YELLOW}┃{RESET}")

    for line in lines:
        print(f"{YELLOW}┃{RESET} {RED}{line:<{width}}{RESET} {YELLOW}┃{RESET}")

    print(f"{YELLOW}┗{border}┛{RESET}")
    print(f"{GRAY}[INFO] Full link length: {len(value)} characters{RESET}")


def create_link_qr(link):
    filename = (
        datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_" + str(random.randint(1000, 9999)) + ".png"
    )
    path = QR_DIR / filename

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4
    )
    qr.add_data(link)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(path)

    path.chmod(0o600)
    print(f"\n{GREEN}[QR CREATED]{RESET} {path}")
    return path


def run_operator(operator):
    data = load_links()
    available = [
        link.strip()
        for link in data[operator]
        if isinstance(link, str)
        and link.strip().startswith(("https://", "http://"))
    ]

    print(f"\n{RED}AMX OPERATOR CENTER{RESET}")
    print(f"{GRAY}Selected: {operator}{RESET}")

    if not available:
        print(f"\n{YELLOW}[EMPTY] No authorized links configured.{RESET}")
        print("The 8 slots are ready in data/operator_links.json.")
        return

    selected = random.choice(available)

    amx_loading_effect()

    show_link_box(selected)
    qr_path = create_link_qr(selected)
    print_qr_terminal(qr_path)


if __name__ == "__main__":
    print("1. IRANCELL")
    print("2. HAMRAH AVAL")
    print("3. RIGHTEL")
    choice = input("Select operator: ").strip()
    mapping = {"1": OPERATORS[0], "2": OPERATORS[1], "3": OPERATORS[2]}
    if choice in mapping:
        run_operator(mapping[choice])



def print_qr_terminal(path):
    try:
        from PIL import Image

        image = Image.open(path).convert("1")

        # Compact terminal preview: 30 columns, approximately 15 rows
        target_width = 30
        target_height = 30

        image = image.resize((target_width, target_height))

        print("\n\033[97mAMX QR PREVIEW — COMPACT\033[0m")

        for y in range(0, target_height, 2):
            row = ""
            for x in range(target_width):
                top = image.getpixel((x, y))
                bottom = image.getpixel((x, min(y + 1, target_height - 1)))

                if top == 0 and bottom == 0:
                    row += "█"
                elif top == 0:
                    row += "▀"
                elif bottom == 0:
                    row += "▄"
                else:
                    row += " "

            print(row)

    except Exception as error:
        print("[QR PREVIEW ERROR]", error)



def main():
    print("1. IRANCELL")
    print("2. HAMRAH AVAL")
    print("3. RIGHTEL")

    mapping = {
        "1": "IRANCELL",
        "2": "HAMRAH AVAL",
        "3": "RIGHTEL"
    }

    choice = input("Select operator: ").strip()

    if choice in mapping:
        run_operator(mapping[choice])
    else:
        print("[ERROR] Invalid selection.")




if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\nAMX stopped by user.")
