"""
core/interface_detector.py
===========================
Scans the system for available serial / USB interfaces.
Works on Linux (Ubuntu) using /dev/tty* and pyserial.

Returned interface dict fields:
  port        - e.g. /dev/ttyUSB0
  description - human-readable device name
  hwid        - hardware ID string (USB VID:PID)
  type        - 'USB' | 'ACM' | 'Serial' | 'Unknown'
"""

from utils.colors import Colors

try:
    import serial.tools.list_ports as list_ports
    PYSERIAL_AVAILABLE = True
except ImportError:
    PYSERIAL_AVAILABLE = False


class InterfaceDetector:
    # Known IMU / microcontroller USB descriptions (case-insensitive substrings)
    KNOWN_DEVICES = [
        "arduino", "ch340", "cp210", "ftdi", "stm32",
        "teensy", "esp32", "esp8266", "mpu", "bno",
        "silabs", "prolific",
    ]

    def scan(self):
        """
        Returns list of dicts describing available serial ports.
        Falls back to empty list if pyserial is not installed.
        """
        if not PYSERIAL_AVAILABLE:
            return []

        ports = []
        for p in list_ports.comports():
            ports.append({
                "port":        p.device,
                "description": p.description or "Unknown device",
                "hwid":        p.hwid or "",
                "type":        self._classify(p),
                "likely_imu":  self._is_likely_imu(p),
            })

        # Sort: likely IMU devices first, then alphabetical
        ports.sort(key=lambda x: (not x["likely_imu"], x["port"]))
        return ports

    def print_interfaces(self, interfaces):
        """Pretty-print the detected interfaces table."""
        print(f"\n{Colors.BOLD}{'─'*60}{Colors.RESET}")
        print(f"{Colors.CYAN}  DETECTED SERIAL / USB INTERFACES{Colors.RESET}")
        print(f"{Colors.BOLD}{'─'*60}{Colors.RESET}")

        if not PYSERIAL_AVAILABLE:
            print(f"  {Colors.YELLOW}[!] pyserial not installed.{Colors.RESET}")
            print(f"      Run:  pip3 install pyserial\n")
            return

        if not interfaces:
            print(f"  {Colors.YELLOW}No interfaces found.{Colors.RESET}")
            print(f"  Plug in your IMU device and retry, or use --demo.\n")
            return

        for i, iface in enumerate(interfaces, start=1):
            tag   = f"{Colors.GREEN}[IMU?]{Colors.RESET} " if iface["likely_imu"] else "       "
            port  = f"{Colors.WHITE}{iface['port']:<18}{Colors.RESET}"
            desc  = iface["description"][:38]
            print(f"  {i}.  {tag}{port}  {desc}")

        print(f"{Colors.BOLD}{'─'*60}{Colors.RESET}\n")

    # ------------------------------------------------------------------ #
    #  Private helpers                                                     #
    # ------------------------------------------------------------------ #

    def _classify(self, port):
        dev = port.device.lower()
        if "usb" in dev:    return "USB"
        if "acm" in dev:    return "ACM"
        if "ttyS" in dev:   return "Serial"
        return "Unknown"

    def _is_likely_imu(self, port):
        combined = (
            (port.description or "") + " " + (port.hwid or "")
        ).lower()
        return any(kw in combined for kw in self.KNOWN_DEVICES)
