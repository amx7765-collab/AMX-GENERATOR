
import os
import qrcode
from config_validator import validate_config
import secrets
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE, "configs")
QR_DIR = os.path.join(BASE, "qr")

os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(QR_DIR, exist_ok=True)


def generate_qr():
    print("\033[91m")
    print("================================")
    print("       AMX QR GENERATOR")
    print("================================")
    print("\033[0m")

    print("Paste your authorized config.")
    print("Type END on a separate line when finished.\n")

    lines = []

    while True:
        try:
            line = input()
        except EOFError:
            print("\nInput cancelled.")
            return

        if line.strip() == "END":
            break

        lines.append(line)

    config = "\n".join(lines).strip()

    if not config:
        print("\n[ERROR] Empty configuration.")
        return

    if len(config) > 10000:
        print("\n[ERROR] Configuration is too large.")
        return

    valid, message = validate_config(config)

    if not valid:
        print(f"\n[INVALID] {message}")
        print("QR was not created.")
        return

    print(f"\n[VALID] {message}")

    config_id = (
        datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_"
        + secrets.token_hex(3)
    )

    config_file = os.path.join(
        CONFIG_DIR, f"{config_id}.conf"
    )

    qr_file = os.path.join(
        QR_DIR, f"{config_id}.png"
    )

    try:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4
        )

        qr.add_data(config)
        qr.make(fit=True)

        image = qr.make_image(
            fill_color="#B5122B",
            back_color="white"
        )

        image.save(qr_file)

        with open(config_file, "w", encoding="utf-8") as file:
            file.write(config)

        os.chmod(config_file, 0o600)
        os.chmod(qr_file, 0o600)

        print("\n\033[92m[SUCCESS] QR GENERATED\033[0m")
        print("--------------------------------")
        print(f"Config ID : {config_id}")
        print(f"Config    : {config_file}")
        print(f"QR Image  : {qr_file}")
        print("--------------------------------")
        print("Private configuration saved locally.")

    except Exception as error:
        print(f"\n[ERROR] {error}")


if __name__ == "__main__":
    generate_qr()
