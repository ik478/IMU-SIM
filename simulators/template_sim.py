"""
simulators/template_sim.py
===========================
TEMPLATE — copy this file when adding a new simulator.

Steps:
  1. Copy this file to  simulators/your_name_sim.py
  2. Rename the class to  YourNameSimulator
  3. Implement  _get_data()  and  run()
  4. Register it in  core/registry.py
  5. (Optional) create  ui/your_name_display.py  for the visualisation
"""

import time
from simulators.base_simulator import BaseSimulator, IMUData


class TemplateSimulator(BaseSimulator):
    """Replace this docstring with a description of your simulator."""

    def run(self):
        self.setup()
        try:
            while True:
                data = self._get_data()
                # TODO: pass data to your display class
                print(data)
                time.sleep(0.05)
        except KeyboardInterrupt:
            pass
        finally:
            self.teardown()

    def _get_data(self) -> IMUData:
        """
        Return one IMUData sample.
        In demo mode: return synthetic values.
        In hardware mode: read from self._serial.
        """
        # Example: static data
        return IMUData(
            roll=0.0, pitch=0.0, yaw=0.0,
            ax=0.0, ay=0.0, az=9.81,
            gx=0.0, gy=0.0, gz=0.0,
            temp=25.0,
        )

    def setup(self):
        """Optional: open serial, print calibration prompts, etc."""
        if not self.demo:
            self._open_serial()

    def teardown(self):
        super().teardown()   # closes serial if open
