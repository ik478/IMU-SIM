"""
simulators/drone_sim.py
========================
Quadcopter orientation simulator.

Hardware mode:
  Reads CSV lines from serial:  roll,pitch,yaw,ax,ay,az,gx,gy,gz[,temp]
  Example Arduino sketch output:  Serial.println("12.3,-5.1,270.0,0.0,0.0,9.8,0,0,0");

Demo mode:
  Generates synthetic sinusoidal motion so you can test the display
  without any hardware connected.

To extend this simulator:
  - Add more serial parsers in _parse_line()
  - Add calibration in setup()
  - Tweak the display by editing ui/drone_display.py
"""

import time
import math
import threading
from simulators.base_simulator import BaseSimulator, IMUData
from ui.drone_display import DroneDisplay
from utils.colors import Colors
from utils.data_logger import DataLogger


class DroneSimulator(BaseSimulator):

    REFRESH_HZ  = 20          # display refresh rate
    LOG_ENABLED = True        # set False to disable CSV logging

    def __init__(self, port, baud, demo):
        super().__init__(port, baud, demo)
        self._display = DroneDisplay()
        self._logger  = DataLogger("drone") if self.LOG_ENABLED else None
        self._running = False
        self._latest  = self._zero_data()
        self._lock    = threading.Lock()

    # ------------------------------------------------------------------ #
    #  BaseSimulator interface                                             #
    # ------------------------------------------------------------------ #

    def run(self):
        self.setup()
        self._running = True

        # If real hardware: read in background thread, display in main thread
        if not self.demo:
            reader = threading.Thread(target=self._serial_reader_loop, daemon=True)
            reader.start()

        try:
            self._display_loop()
        finally:
            self._running = False
            self.teardown()
            if self._logger:
                self._logger.close()

    def _get_data(self) -> IMUData:
        """Demo mode: smooth sinusoidal fake flight."""
        t = time.time()
        roll  = 30.0  * math.sin(t * 0.7)
        pitch = 20.0  * math.sin(t * 0.5 + 1.0)
        yaw   = (t * 18.0) % 360.0          # slow spin
        ax    = round(math.sin(t) * 0.5, 3)
        ay    = round(math.cos(t) * 0.5, 3)
        az    = round(9.81 + math.sin(t * 2) * 0.2, 3)
        gx    = round(math.sin(t * 1.3) * 5, 2)
        gy    = round(math.cos(t * 0.9) * 5, 2)
        gz    = round(math.sin(t * 0.4) * 3, 2)
        temp  = 25.0 + math.sin(t * 0.1) * 2
        return IMUData(roll, pitch, yaw, ax, ay, az, gx, gy, gz, temp)

    # ------------------------------------------------------------------ #
    #  Setup / teardown                                                    #
    # ------------------------------------------------------------------ #

    def setup(self):
        if self.demo:
            print(f"  {Colors.GREEN}[DEMO]{Colors.RESET} Synthetic IMU data — no hardware needed.")
            time.sleep(0.5)
            return

        print(f"  Opening {self.port} @ {self.baud} baud ... ", end="", flush=True)
        try:
            self._open_serial()
            print(f"{Colors.GREEN}OK{Colors.RESET}")
            time.sleep(0.1)   # let device settle
        except RuntimeError as e:
            print(f"{Colors.RED}FAILED{Colors.RESET}")
            print(f"  {e}")
            raise

    # ------------------------------------------------------------------ #
    #  Internal loops                                                      #
    # ------------------------------------------------------------------ #

    def _display_loop(self):
        """Renders display at REFRESH_HZ. Runs on main thread."""
        interval = 1.0 / self.REFRESH_HZ
        while self._running:
            t0 = time.time()

            if self.demo:
                data = self._get_data()
            else:
                with self._lock:
                    data = self._latest

            self._display.render(data)

            if self._logger:
                self._logger.log(data)

            elapsed = time.time() - t0
            time.sleep(max(0, interval - elapsed))

    def _serial_reader_loop(self):
        """Reads serial in background; stores latest parsed sample."""
        while self._running:
            line = self._read_line()
            if not line:
                continue
            data = self._parse_line(line)
            if data:
                with self._lock:
                    self._latest = data

    def _parse_line(self, line: str):
        """
        Parse a CSV line from the Arduino/MCU.
        Expected format: roll,pitch,yaw,ax,ay,az,gx,gy,gz[,temp]

        Returns IMUData or None on parse failure.
        Extend this method to support JSON or other formats.
        """
        try:
            parts = [float(x) for x in line.split(",")]
            if len(parts) < 9:
                return None
            temp = parts[9] if len(parts) > 9 else 25.0
            return IMUData(*parts[:9], temp)
        except ValueError:
            return None     # silently skip malformed lines

    def _zero_data(self):
        return IMUData(0, 0, 0, 0, 0, 9.81, 0, 0, 0, 25.0)
