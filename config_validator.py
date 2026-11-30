import re

MAX_CONFIG_SIZE = 10000

def validate_config(config):
    config = config.strip()

    if not config:
        return False, "Configuration is empty."

    if len(config) > MAX_CONFIG_SIZE:
        return False, "Configuration is too large."

    if config.startswith("wireguard://"):
        if len(config) < 30 or any(c.isspace() for c in config):
            return False, "WireGuard URI format appears incomplete."
        return True, "WireGuard URI structure detected."

    sections = {}
    current = None

    for raw in config.splitlines():
        line = raw.strip()

        if not line or line.startswith(("#", ";")):
            continue

        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].strip().lower()
            sections.setdefault(current, {})
            continue

        if "=" in line and current:
            key, value = line.split("=", 1)
            sections[current][key.strip().lower()] = value.strip()

    if "interface" not in sections:
        return False, "Missing section: [Interface]"

    if "peer" not in sections:
        return False, "Missing section: [Peer]"

    required = {
        "interface": ("privatekey", "address"),
        "peer": ("publickey", "endpoint", "allowedips"),
    }

    for section, fields in required.items():
        for field in fields:
            if not sections[section].get(field):
                return False, f"Missing or empty field: {field}"

    endpoint = sections["peer"]["endpoint"]
    if ":" not in endpoint:
        return False, "Endpoint format appears incomplete."

    return True, "WireGuard configuration structure is valid."
