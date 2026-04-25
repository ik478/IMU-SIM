#!/usr/bin/env python3
"""
IMU Sim CLI - Main Entry Point
================================
Run this file to launch the simulator selection menu.

Usage:
    python3 main.py
    python3 main.py --sim drone
    python3 main.py --port /dev/ttyUSB0 --baud 115200
"""

import argparse
import sys
from core.app import App


def parse_args():
    parser = argparse.ArgumentParser(
        description="IMU Sim CLI - Drone Orientation Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 main.py                          # Interactive menu
  python3 main.py --sim drone              # Launch drone sim directly
  python3 main.py --port /dev/ttyUSB0     # Use specific serial port
  python3 main.py --baud 115200           # Set baud rate
  python3 main.py --demo                  # Run without hardware (demo mode)
        """
    )
    parser.add_argument("--sim",    type=str, help="Simulator to launch (e.g. drone)")
    parser.add_argument("--port",   type=str, help="Serial port (e.g. /dev/ttyUSB0)")
    parser.add_argument("--baud",   type=int, default=115200, help="Baud rate (default: 115200)")
    parser.add_argument("--demo",   action="store_true", help="Demo mode - no hardware needed")
    parser.add_argument("--list",   action="store_true", help="List available simulators and exit")
    return parser.parse_args()


def main():
    args = parse_args()
    app = App(args)

    if args.list:
        app.list_simulators()
        sys.exit(0)

    app.run()


if __name__ == "__main__":
    main()
