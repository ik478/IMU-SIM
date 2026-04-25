"""
simulators/base_simulator.py
=============================
Abstract base class for all simulators.

Every new simulator MUST subclass this and implement:
  - run()        → main loop
  - _get_data()  → return IMUData namedtuple

Optional overrides:
  - setup()      → called once before the loop (hardware init etc.)
  - teardown()   → called on exit
"""

from abc import ABC, abstractmethod
from collections import namedtuple

# Standard IMU data packet shared across all simulators
IMUData = namedtuple("IMUData", [
    "roll",     # degrees  -180 to +180
    "pitch",    # degrees  -90  to +90
    "yaw",      # degrees  0    to 360
    "ax",       # m/s²  accel x
    "ay",       # m/s²  accel y
    "az",       # m/s²  accel z
    "gx",       # deg/s gyro x
    "gy",       # deg/s gyro y
    "gz",       # deg/s gyro z
    "temp",     # °C    (if sensor supports it)
])


class BaseSimulator(ABC):
    """
    Base class for all simulators.

    Args:
        port  : Serial port string or None for demo mode
        baud  : Baud rate integer
        demo  : True = generate synthetic data, False = read from hardware
    """

    def __init__(self, port: str | None, baud: int, demo: bool):
        self.port  = port
        self.baud  = baud
        self.demo  = demo
        self._serial = None          # populated by _open_serial() if needed

    # ------------------------------------------------------------------ #
    #  Must implement                                                      #
    # ------------------------------------------------------------------ #

    @abstractmethod
    def run(self):
        """Main simulator loop. Call setup() first, teardown() on exit."""
        ...

    @abstractmethod
    def _get_data(self) -> IMUData:
        """Read one sample. Return an IMUData namedtuple."""
        ...

    # ------------------------------------------------------------------ #
    #  Optional overrides                                                  #
    # ------------------------------------------------------------------ #

    def setup(self):
        """Override to do hardware init, calibration prompts, etc."""
        pass

    def teardown(self):
        """Override to cleanly close hardware connections."""
        if self._serial and self._serial.is_open:
            self._serial.close()

    # ------------------------------------------------------------------ #
    #  Shared helpers available to subclasses                             #
    # ------------------------------------------------------------------ #

    def _open_serial(self):
        """Open self._serial. Raises RuntimeError on failure."""
        try:
            import serial
            self._serial = serial.Serial(self.port, self.baud, timeout=1)
        except Exception as e:
            raise RuntimeError(f"Cannot open {self.port} at {self.baud} baud: {e}")

    def _read_line(self) -> str:
        """Read one newline-terminated line from serial. Returns '' on timeout."""
        if self._serial is None:
            return ""
        try:
            return self._serial.readline().decode("utf-8", errors="ignore").strip()
        except Exception:
            return ""
