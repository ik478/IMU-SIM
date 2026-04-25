# IMU Sim CLI

A modular, expandable terminal simulator for visualising IMU (Inertial Measurement Unit) sensor data — built for Ubuntu. Designed to be extended easily as you build more vehicles.

---

## Quick Start

```bash
# 1. Install dependencies
bash install.sh

# 2. Run in demo mode (no hardware needed)
python3 main.py --demo

# 3. Run with real hardware
python3 main.py
```

---

## Project Structure

```
imu-sim/
│
├── main.py                     ← Entry point, CLI argument parsing
│
├── core/
│   ├── app.py                  ← Top-level controller (detect → pick → launch)
│   ├── registry.py             ← Register new simulators here
│   └── interface_detector.py   ← Scans USB/serial ports, prints table
│
├── simulators/
│   ├── base_simulator.py       ← Abstract base class all sims inherit from
│   ├── drone_sim.py            ← Quadcopter orientation simulator  ✓
│   └── template_sim.py         ← Copy this to add a new simulator
│
├── ui/
│   ├── banner.py               ← ASCII art startup banner
│   ├── menu.py                 ← Numbered-choice menus (interface & sim picker)
│   └── drone_display.py        ← Terminal renderer for drone sim
│
├── utils/
│   ├── colors.py               ← ANSI color constants
│   └── data_logger.py          ← Logs IMU samples to CSV in logs/
│
├── logs/                       ← Auto-created, CSV recordings saved here
├── requirements.txt
└── install.sh
```

---

## CLI Usage

```
python3 main.py                          # Interactive menu
python3 main.py --demo                   # Demo mode — no IMU hardware needed
python3 main.py --sim drone              # Launch drone simulator directly
python3 main.py --port /dev/ttyUSB0     # Use a specific serial port
python3 main.py --baud 115200           # Set baud rate (default: 115200)
python3 main.py --list                  # List all registered simulators
```

---

## Arduino / MCU Serial Protocol

Send CSV lines from your microcontroller over USB serial:

```
roll,pitch,yaw,ax,ay,az,gx,gy,gz[,temp]
```

Example:
```
12.3,-5.1,270.0,0.01,-0.02,9.81,0.5,-1.2,0.1,24.5
```

- Angles in degrees: Roll ±180°, Pitch ±90°, Yaw 0–360°
- Accelerometer in m/s²
- Gyroscope in °/s
- Temperature in °C (optional)

---

## Adding a New Simulator

1. Copy `simulators/template_sim.py` → `simulators/rover_sim.py`
2. Rename the class to `RoverSimulator`
3. Implement `_get_data()` (and optionally `setup()` / `teardown()`)
4. Create `ui/rover_display.py` for the visual
5. Register in `core/registry.py`:

```python
from simulators.rover_sim import RoverSimulator

SIMULATORS = {
    "drone": { ... },
    "rover": {
        "class":       RoverSimulator,
        "description": "Ground rover tilt & heading display",
    },
}
```

That's it — the menu and CLI flags pick it up automatically.

---

## Permissions (Ubuntu)

To access `/dev/ttyUSB0` without sudo:

```bash
sudo usermod -aG dialout $USER
# Log out and back in
```

---

## Data Logging

Every session automatically saves to `logs/drone_YYYYMMDD_HHMMSS.csv`.
Disable by setting `LOG_ENABLED = False` in `simulators/drone_sim.py`.
