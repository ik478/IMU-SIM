"""
core/app.py
===========
Central application controller.
Handles the top-level flow: detect interfaces → pick simulator → run.

To add a new simulator later:
  1. Create simulators/your_sim.py  (subclass BaseSimulator)
  2. Register it in core/registry.py
"""

import sys
from core.registry import SimulatorRegistry
from core.interface_detector import InterfaceDetector
from ui.menu import MenuUI
from ui.banner import print_banner


class App:
    def __init__(self, args):
        self.args   = args
        self.registry = SimulatorRegistry()
        self.detector = InterfaceDetector()

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def run(self):
        print_banner()

        # Step 1: Detect available serial/USB interfaces
        interfaces = self.detector.scan()
        self.detector.print_interfaces(interfaces)

        # Step 2: Resolve which port to use
        port = self._resolve_port(interfaces)

        # Step 3: Choose simulator
        sim_key = self._resolve_simulator()

        # Step 4: Launch
        self._launch(sim_key, port)

    def list_simulators(self):
        print_banner()
        print("Available simulators:\n")
        for key, meta in self.registry.all().items():
            print(f"  {key:<12}  {meta['description']}")
        print()

    # ------------------------------------------------------------------ #
    #  Private helpers                                                     #
    # ------------------------------------------------------------------ #

    def _resolve_port(self, interfaces):
        """Return port string: CLI arg > user pick > demo-mode None."""
        if self.args.demo:
            print("\n[DEMO MODE] No hardware required — using synthetic IMU data.\n")
            return None

        if self.args.port:
            return self.args.port

        if not interfaces:
            print("\n[!] No serial interfaces found.")
            print("    Connect your IMU device or run with --demo flag.\n")
            ans = input("Continue in DEMO mode? [y/N]: ").strip().lower()
            if ans == "y":
                return None
            sys.exit(0)

        if len(interfaces) == 1:
            chosen = interfaces[0]["port"]
            print(f"\n[Auto-selected] {chosen}\n")
            return chosen

        return MenuUI.pick_interface(interfaces)

    def _resolve_simulator(self):
        """Return sim key: CLI arg > interactive menu."""
        if self.args.sim:
            key = self.args.sim.lower()
            if key not in self.registry.all():
                print(f"[ERROR] Unknown simulator '{key}'. Use --list to see options.")
                sys.exit(1)
            return key

        return MenuUI.pick_simulator(self.registry.all())

    def _launch(self, sim_key, port):
        """Instantiate and run the chosen simulator."""
        sim_class = self.registry.get(sim_key)
        sim = sim_class(
            port=port,
            baud=self.args.baud,
            demo=self.args.demo or (port is None),
        )
        try:
            sim.run()
        except KeyboardInterrupt:
            print("\n\n[Ctrl+C] Simulator stopped. Goodbye!\n")
