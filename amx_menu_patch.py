from pathlib import Path

p = Path("config.py")
src = p.read_text()

start = src.index("def main_menu():")
end = src.index('if __name__ == "__main__":')

new = r'''
def run_screen(title, action, wait=True):
    clear()
    header()
    print(f"\n  {BR}{title}{RESET}\n")
    action()
    if wait:
        pause()


def config_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}CONFIGURATION CENTER{RESET}\n")
        option("1", "VIEW CONFIGS")
        option("2", "DELETE CONFIG")
        option("3", "SEARCH CONFIGS")
        option("4", "INSPECT CONFIG")
        option("5", "CONFIG HEALTH")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        actions = {
            "1": list_configs,
            "2": delete_config,
            "3": search_configs,
            "4": inspect_configs,
            "5": run_health_check,
        }
        if c == "0":
            return
        if c in actions:
            run_screen("CONFIGURATION", actions[c])
        else:
            print("Invalid option.")
            time.sleep(1)


def wireguard_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}WIREGUARD CENTER{RESET}\n")
        option("1", "BUILD CONFIG")
        option("2", "VIEW CONFIGS")
        option("3", "INSPECT CONFIGS")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("WIREGUARD BUILDER", build_wireguard)
        elif c == "2":
            run_screen("SAVED CONFIGS", list_configs)
        elif c == "3":
            run_screen("CONFIG INSPECTOR", inspect_configs)
        else:
            print("Invalid option.")
            time.sleep(1)


def operator_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}OPERATOR CENTER{RESET}\n")
        option("1", "IRANCELL")
        option("2", "HAMRAH AVAL")
        option("3", "RIGHTEL")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        names = {"1": "IRANCELL", "2": "HAMRAH AVAL", "3": "RIGHTEL"}
        if c == "0":
            return
        if c in names:
            select_operator(names[c])
            operator_menu(names[c])
        else:
            print("Invalid option.")
            time.sleep(1)


def log_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}SYSTEM LOG{RESET}\n")
        option("1", "VIEW LOGS")
        option("2", "CLEAR LOGS")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("RECENT LOGS", show_logs)
        elif c == "2":
            run_screen("CLEAR LOGS", clear_logs)
        else:
            print("Invalid option.")
            time.sleep(1)


def system_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}SYSTEM CENTER{RESET}\n")
        option("1", "AMX DASHBOARD")
        option("2", "SYSTEM INFORMATION")
        option("3", "SYSTEM LOG")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        elif c == "1":
            run_screen("AMX DASHBOARD", show_dashboard)
        elif c == "2":
            def info():
                print(f"  Version   : {VERSION}")
                print(f"  Developer : {AUTHOR}")
                print("  Platform  : Termux / Linux")
                print("  Server    : Not configured")
                print("  Network   : Not tested")
            run_screen("SYSTEM INFORMATION", info)
        elif c == "3":
            log_center()
        else:
            print("Invalid option.")
            time.sleep(1)


def advanced_center():
    while True:
        clear()
        header()
        print(f"\n  {BR}ADVANCED MODULES{RESET}\n")
        option("1", "RANDOM CONFIG")
        option("2", "WARP ENGINE")
        option("3", "V2RAY / NEKOBOX")
        option("4", "ACTIVATION SYSTEM")
        option("0", "BACK")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        if c == "0":
            return
        titles = {
            "1": ("RANDOM CONFIG", "RANDOM PROFILE SELECTION"),
            "2": ("WARP ENGINE", "CLOUDFLARE WARP MODULE"),
            "3": ("CLIENT COMPATIBILITY", "V2RAY / NEKOBOX"),
            "4": ("ACTIVATION SYSTEM", "USER ACCESS MANAGEMENT"),
        }
        if c in titles:
            title, desc = titles[c]
            submenu(title, desc, [
                ("1", "OPEN MODULE", "Not connected yet"),
                ("0", "BACK", "Return"),
            ])
        else:
            print("Invalid option.")
            time.sleep(1)


def qr_center():
    submenu("QR GENERATOR", "QR CODE MANAGEMENT", [
        ("1", "GENERATE QR", "From a valid configuration"),
        ("2", "SAVE QR", "Save QR image"),
        ("0", "BACK", "Return"),
    ])


def main_menu():
    while True:
        clear()
        header()
        status_panel()
        print(f"\n  {BR}{BOLD}MAIN MENU{RESET}\n")
        option("01", "OPERATORS", "IRANCELL / HAMRAH AVAL / RIGHTEL")
        option("02", "CONFIG CENTER", "View, delete, search, inspect, health")
        option("03", "WIREGUARD CENTER", "Build and inspect local configs")
        option("04", "PROFILE MANAGER", "Manage saved profiles")
        option("05", "IMPORT CENTER", "Import and validate files")
        option("06", "EXPORT CENTER", "Export profiles as TXT or JSON")
        option("07", "QR CENTER", "QR code tools")
        option("08", "BACKUP CENTER", "Create and verify backups")
        option("09", "SYSTEM CENTER", "Dashboard, information and logs")
        option("10", "ADVANCED MODULES", "Random / WARP / V2Ray / Activation")
        line()
        print(f"  {BR}[00]{RESET} {W}EXIT{RESET}")
        c = input(f"\n  {BR}AMX {W}>> {RESET}").strip()
        c = c.lstrip("0") or "0"

        if c == "0":
            clear()
            print(f"\n  {BR}AMX GENERATOR{RESET}")
            print(f"  {GRAY}Session closed. Goodbye!{RESET}\n")
            sys.exit(0)
        elif c == "1":
            operator_center()
        elif c == "2":
            config_center()
        elif c == "3":
            wireguard_center()
        elif c == "4":
            run_screen("PROFILE MANAGER", profile_menu, wait=False)
        elif c == "5":
            run_screen("IMPORT CENTER", import_menu, wait=False)
        elif c == "6":
            run_screen("EXPORT CENTER", export_menu, wait=False)
        elif c == "7":
            qr_center()
        elif c == "8":
            run_screen("BACKUP CENTER", backup_menu, wait=False)
        elif c == "9":
            system_center()
        elif c == "10":
            advanced_center()
        else:
            print(f"\n  {R}Invalid option!{RESET}")
            time.sleep(1)


'''

p.write_text(src[:start] + new + src[end:])
print("Main menu updated.")
