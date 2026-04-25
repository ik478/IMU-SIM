"""
utils/data_logger.py
=====================
Logs IMU samples to a CSV file for post-processing / debugging.

File is saved to:  logs/<sim_name>_YYYYMMDD_HHMMSS.csv

Usage:
  logger = DataLogger("drone")
  logger.log(imu_data)
  logger.close()
"""

import os
import csv
import time
from datetime import datetime


class DataLogger:
    LOGS_DIR = "logs"

    HEADER = [
        "timestamp",
        "roll", "pitch", "yaw",
        "ax", "ay", "az",
        "gx", "gy", "gz",
        "temp",
    ]

    def __init__(self, sim_name: str):
        os.makedirs(self.LOGS_DIR, exist_ok=True)
        ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.LOGS_DIR}/{sim_name}_{ts}.csv"
        self._file   = open(filename, "w", newline="")
        self._writer = csv.writer(self._file)
        self._writer.writerow(self.HEADER)
        self._path   = filename
        print(f"  [Logger] Writing to {filename}")

    def log(self, data):
        """Write one IMUData row."""
        self._writer.writerow([
            round(time.time(), 4),
            round(data.roll,  3),
            round(data.pitch, 3),
            round(data.yaw,   3),
            round(data.ax,    4),
            round(data.ay,    4),
            round(data.az,    4),
            round(data.gx,    3),
            round(data.gy,    3),
            round(data.gz,    3),
            round(data.temp,  2),
        ])

    def close(self):
        self._file.flush()
        self._file.close()
        print(f"\n  [Logger] Saved → {self._path}")
