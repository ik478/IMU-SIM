"""
utils/colors.py
================
ANSI escape code constants.
Import Colors and use e.g.  Colors.RED + text + Colors.RESET

All codes are empty strings when the terminal doesn't support color
(e.g. when piped to a file).  Call Colors.disable() to force this.
"""

import sys


class Colors:
    # Foreground
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    # Styles
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RESET   = "\033[0m"

    @classmethod
    def disable(cls):
        """Strip all color codes (e.g. when writing to log file)."""
        for attr in ("RED","GREEN","YELLOW","BLUE","MAGENTA","CYAN","WHITE","BOLD","DIM","RESET"):
            setattr(cls, attr, "")

    @classmethod
    def auto_disable(cls):
        """Disable colors if stdout is not a real terminal."""
        if not sys.stdout.isatty():
            cls.disable()


# Auto-disable when output is redirected
Colors.auto_disable()
