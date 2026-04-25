"""
ui/banner.py
=============
Startup ASCII banner.
Edit freely — it's purely cosmetic.
"""

from utils.colors import Colors


BANNER = r"""
  ██╗███╗   ███╗██╗   ██╗    ███████╗██╗███╗   ███╗
  ██║████╗ ████║██║   ██║    ██╔════╝██║████╗ ████║
  ██║██╔████╔██║██║   ██║    ███████╗██║██╔████╔██║
  ██║██║╚██╔╝██║██║   ██║    ╚════██║██║██║╚██╔╝██║
  ██║██║ ╚═╝ ██║╚██████╔╝    ███████║██║██║ ╚═╝ ██║
  ╚═╝╚═╝     ╚═╝ ╚═════╝     ╚══════╝╚═╝╚═╝     ╚═╝ik
"""

SUBTITLE = "  IMU Orientation Simulator By ik ·  v0.1  ·  Ubuntu"


def print_banner():
    print(f"{Colors.CYAN}{BANNER}{Colors.RESET}")
    print(f"{Colors.DIM}{SUBTITLE}{Colors.RESET}\n")
