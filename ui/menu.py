"""
ui/menu.py
===========
Interactive numbered-choice menus for interface and simulator selection.
Pure stdlib — no curses or external deps needed.
"""

import sys
from utils.colors import Colors


class MenuUI:

    @staticmethod
    def pick_interface(interfaces):
        """
        Prompt user to pick one of the detected serial interfaces.
        Returns the port string (e.g. '/dev/ttyUSB0').
        """
        print(f"{Colors.BOLD}  Select an interface:{Colors.RESET}\n")
        # for i, iface in enumerate(interfaces, start=1):
        #     tag = f"{Colors.GREEN}[IMU?]{Colors.RESET} " if iface["likely_imu"] else "       "
        #     print(f"    {i}.  {tag}{iface['port']:<18}  {iface['description']}")
        print(f"    0.  {Colors.DIM}DEMO mode (no hardware){Colors.RESET}")
        # print()

        while True:
            try:
                raw = input("  Enter number: ").strip()
                choice = int(raw)
            except (ValueError, EOFError):
                print("  Please enter a valid number.")
                continue

            if choice == 0:
                return None
            if 1 <= choice <= len(interfaces):
                selected = interfaces[choice - 1]["port"]
                print(f"\n  {Colors.GREEN}Selected:{Colors.RESET} {selected}\n")
                return selected

            print(f"  Out of range. Enter 0–{len(interfaces)}.")

    @staticmethod
    def pick_simulator(registry: dict):
        """
        Prompt user to pick a simulator from the registry.
        Returns the key string (e.g. 'drone').
        """
        keys = list(registry.keys())

        print(f"\n{Colors.BOLD}  Select a simulator:{Colors.RESET}\n")
        for i, key in enumerate(keys, start=1):
            desc = registry[key]["description"]
            print(f"    {i}.  {Colors.CYAN}{key:<12}{Colors.RESET}  {desc}")
        print()

        while True:
            try:
                raw = input("  Enter number: ").strip()
                choice = int(raw)
            except (ValueError, EOFError):
                print("  Please enter a valid number.")
                continue

            if 1 <= choice <= len(keys):
                selected = keys[choice - 1]
                print(f"\n  {Colors.GREEN}Launching:{Colors.RESET} {selected}\n")
                return selected

            print(f"  Out of range. Enter 1–{len(keys)}.")
