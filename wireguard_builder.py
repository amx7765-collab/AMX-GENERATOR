from pathlib import Path
from datetime import datetime
import secrets

from config_validator import validate_config
from system_logger import log_event

BASE = Path(__file__).resolve().parent
CONFIG_DIR = BASE / "configs"

def build_wireguard():
    print("\n========== WIREGUARD CONFIG BUILDER ==========")
    print("Use only keys and endpoint information from your own authorized server.")
    print("Never share your private key.")

    private_key = input("\nClient PrivateKey: ").strip()
    address = input("Client Address (e.g. 10.0.0.2/32): ").strip()
    public_key = input("Server PublicKey: ").strip()
    endpoint = input("Server Endpoint (host:port): ").strip()
    allowed_ips = input("AllowedIPs (e.g. 10.0.0.0/24): ").strip()

    values = [private_key, address, public_key, endpoint, allowed_ips]
    if not all(values):
        print("\n[ERROR] All fields are required.")
        return

    content = f"""[Interface]
PrivateKey = {private_key}
Address = {address}

[Peer]
PublicKey = {public_key}
Endpoint = {endpoint}
AllowedIPs = {allowed_ips}
"""

    valid, message = validate_config(content)
    if not valid:
        print(f"\n[INVALID] {message}")
        return

    CONFIG_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    config_id = f"{stamp}_{secrets.token_hex(3)}"
    target = CONFIG_DIR / f"{config_id}.conf"

    target.write_text(content, encoding="utf-8")
    target.chmod(0o600)

    log_event("WIREGUARD_TEMPLATE_CREATED", f"ID={config_id}")
    print("\n[SUCCESS] CONFIG FILE CREATED")
    print(f"ID: {config_id}")
    print(f"File: {target}")
    print("Note: File structure validated; server connectivity not tested.")

if __name__ == "__main__":
    build_wireguard()
