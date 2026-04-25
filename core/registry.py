"""
core/registry.py
================
Central registry of all available simulators.

HOW TO REGISTER A NEW SIMULATOR
---------------------------------
1. Create  simulators/your_sim.py  with a class that extends BaseSimulator
2. Import it here
3. Add an entry to SIMULATORS dict

That's it. The rest of the app picks it up automatically.
"""

from simulators.drone_sim import DroneSimulator
# from simulators.rover_sim import RoverSimulator   # ← future example


SIMULATORS = {
    "drone": {
        "class":       DroneSimulator,
        "description": "Quadcopter orientation — Roll / Pitch / Yaw visualisation",
    },
    # ------------------------------------------------------------------ #
    # Add future simulators below:                                        #
    # "rover": {                                                          #
    #     "class":       RoverSimulator,                                  #
    #     "description": "Ground rover tilt & heading display",           #
    # },                                                                  #
    # ------------------------------------------------------------------ #
}


class SimulatorRegistry:
    def all(self):
        return SIMULATORS

    def get(self, key: str):
        entry = SIMULATORS.get(key)
        if entry is None:
            raise KeyError(f"Simulator '{key}' not found in registry.")
        return entry["class"]
