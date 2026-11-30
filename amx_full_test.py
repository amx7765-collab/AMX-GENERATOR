import os
import ast
import sys
import py_compile
import importlib.util
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(BASE, "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

required = [
    "config.py",
    "qr_generator.py",
    "config_manager.py",
    "operator_manager.py",
    "settings_manager.py",
    "profile_manager.py",
    "dashboard.py",
    "export_manager.py",
    "backup_manager.py",
    "import_manager.py",
    "config_inspector.py",
    "health_manager.py",
    "wireguard_builder.py",
    "search_manager.py",
    "system_logger.py",
    "config_validator.py",
]

folders = [
    "configs", "profiles", "data", "qr", "exports"
]

results = []
errors = []

def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    results.append(f"[{status}] {label} {detail}")
    if not ok:
        errors.append(label)

print("\n========== AMX FULL SYSTEM TEST ==========\n")

# Required files
for name in required:
    path = os.path.join(BASE, name)
    check("FILE " + name, os.path.isfile(path))

# Required folders
for name in folders:
    path = os.path.join(BASE, name)
    check("FOLDER " + name, os.path.isdir(path))

# Python syntax and AST
python_files = []
for root, dirs, files in os.walk(BASE):
    dirs[:] = [
        d for d in dirs
        if d not in ("__pycache__", ".git", "venv")
    ]
    for filename in files:
        if filename.endswith(".py"):
            python_files.append(os.path.join(root, filename))

for path in python_files:
    rel = os.path.relpath(path, BASE)
    try:
        with open(path, "r", encoding="utf-8") as f:
            source = f.read()
        ast.parse(source)
        py_compile.compile(path, doraise=True)
        check("PYTHON " + rel, True)
    except Exception as exc:
        check("PYTHON " + rel, False, str(exc))

# Dependency checks
dependencies = {
    "qrcode": "qrcode",
    "PIL": "Pillow",
    "requests": "requests",
}

for module, package in dependencies.items():
    try:
        found = importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        found = False
    check("DEPENDENCY " + package, found)

# Required functions
functions = {
    "qr_generator.py": ["generate_qr"],
    "config_manager.py": ["list_configs", "delete_config"],
    "profile_manager.py": ["profile_menu"],
    "export_manager.py": ["export_menu"],
    "backup_manager.py": ["backup_menu"],
    "import_manager.py": ["import_menu"],
    "config_inspector.py": ["inspect_configs"],
    "health_manager.py": ["run_health_check"],
    "wireguard_builder.py": ["build_wireguard"],
    "search_manager.py": ["search_configs"],
}

for filename, expected in functions.items():
    path = os.path.join(BASE, filename)
    if not os.path.isfile(path):
        continue
    try:
        with open(path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())
        found = {
            node.name for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        for func in expected:
            check(filename + " -> " + func, func in found)
    except Exception as exc:
        check(filename + " function scan", False, str(exc))

# Report
passed = sum("[PASS]" in item for item in results)
failed = len(errors)

report = [
    "AMX GENERATOR - FULL TEST REPORT",
    "Date: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "Python: " + sys.version.split()[0],
    "Files scanned: " + str(len(python_files)),
    "PASSED: " + str(passed),
    "FAILED: " + str(failed),
    "",
    *results,
    "",
    "NOTE: This is a static and structural test.",
    "It does not verify VPN connectivity, server access,",
    "cryptographic validity, or live network operation."
]

report_text = "\n".join(report)
report_path = os.path.join(
    REPORT_DIR,
    "full_test_report.txt"
)

with open(report_path, "w", encoding="utf-8") as f:
    f.write(report_text)

print(report_text)
print("\nReport saved:", report_path)

# Copy report to Termux clipboard
if os.system("command -v termux-clipboard-set >/dev/null 2>&1") == 0:
    import subprocess
    try:
        subprocess.run(
            ["termux-clipboard-set"],
            input=report_text,
            text=True,
            check=True
        )
        print("\n[OK] REPORT COPIED TO CLIPBOARD")
    except Exception:
        print("\n[INFO] Clipboard copy failed.")
else:
    print("\n[INFO] Install Termux:API for clipboard support.")

print("\n========== TEST FINISHED ==========")
