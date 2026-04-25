"""
ui/drone_display.py
====================
Terminal renderer for drone orientation — three simultaneous views.

  ── TOP VIEW ──       ── FRONT VIEW ──     ── SIDE VIEW ──
  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
  │  Yaw/heading│      │  Roll/bank  │      │  Pitch/nose │
  └─────────────┘      └─────────────┘      └─────────────┘

Each view is drawn into a fixed-size Canvas (character grid) then
printed side-by-side in the terminal.

To customise:
  - Adjust PANEL_W / PANEL_H for different terminal sizes
  - Edit _render_top / _render_front / _render_side for each view's art
  - Edit _attitude_bars() for the gauge style
"""

import math
import shutil
from utils.colors import Colors


# ═══════════════════════════════════════════════════════════════════════════
#  Canvas — a fixed W×H character grid with per-cell ANSI colour
# ═══════════════════════════════════════════════════════════════════════════

class Canvas:
    EMPTY = (" ", "")

    def __init__(self, width: int, height: int):
        self.W = width
        self.H = height
        self._cells = [[list(self.EMPTY) for _ in range(width)] for _ in range(height)]

    def put(self, x: int, y: int, char: str, color: str = ""):
        if 0 <= x < self.W and 0 <= y < self.H:
            self._cells[y][x] = [char, color]

    def text(self, x: int, y: int, s: str, color: str = ""):
        for i, ch in enumerate(s):
            self.put(x + i, y, ch, color)

    def hline(self, x: int, y: int, length: int, char: str = "─", color: str = ""):
        for i in range(length):
            self.put(x + i, y, char, color)

    def vline(self, x: int, y: int, length: int, char: str = "│", color: str = ""):
        for i in range(length):
            self.put(x, y + i, char, color)

    def box(self, x: int, y: int, w: int, h: int, color: str = ""):
        self.put(x,         y,         "┌", color)
        self.put(x + w - 1, y,         "┐", color)
        self.put(x,         y + h - 1, "└", color)
        self.put(x + w - 1, y + h - 1, "┘", color)
        self.hline(x + 1, y,         w - 2, "─", color)
        self.hline(x + 1, y + h - 1, w - 2, "─", color)
        self.vline(x,         y + 1, h - 2, "│", color)
        self.vline(x + w - 1, y + 1, h - 2, "│", color)

    def circle_point(self, cx: int, cy: int, r: float, angle_deg: float,
                     char: str, color: str = ""):
        """Place char at angle on a circle (x scaled ×0.55 for terminal aspect)."""
        a = math.radians(angle_deg)
        x = int(round(cx + r * 0.55 * math.sin(a)))
        y = int(round(cy - r * 0.50 * math.cos(a)))
        self.put(x, y, char, color)

    def render_rows(self) -> list:
        rows = []
        for row in self._cells:
            s = ""
            for (ch, col) in row:
                s += (col + ch + Colors.RESET) if col else ch
            rows.append(s)
        return rows


# ═══════════════════════════════════════════════════════════════════════════
#  DroneDisplay
# ═══════════════════════════════════════════════════════════════════════════

class DroneDisplay:
    PANEL_W = 35
    PANEL_H = 22
    GAP     = 2
    BAR_W   = 28

    def render(self, data):
        self._clear()
        lines = []
        lines += self._header()
        lines += self._three_panels(data)
        lines += self._attitude_bars(data)
        lines += self._sensor_section(data)
        lines += self._footer()
        print("\n".join(lines), end="", flush=True)

    # ------------------------------------------------------------------ #
    #  Layout                                                              #
    # ------------------------------------------------------------------ #

    def _header(self):
        w   = self._term_width()
        sep = "─" * w
        return [
            f"{Colors.CYAN}{sep}{Colors.RESET}",
            f"{Colors.BOLD}{Colors.WHITE}  ✦  IMU SIM  ·  DRONE ORIENTATION  ─  3-VIEW DISPLAY  ✦{Colors.RESET}",
            f"{Colors.CYAN}{sep}{Colors.RESET}",
            "",
        ]

    def _footer(self):
        w = self._term_width()
        return [
            f"{Colors.CYAN}{'─' * w}{Colors.RESET}",
            f"  {Colors.DIM}Ctrl+C to quit   |   TOP: yaw/heading   FRONT: roll/bank   SIDE: pitch/nose{Colors.RESET}",
        ]

    def _three_panels(self, data) -> list:
        W, H = self.PANEL_W, self.PANEL_H
        G    = self.GAP

        top_c   = Canvas(W, H)
        front_c = Canvas(W, H)
        side_c  = Canvas(W, H)

        self._render_top(top_c,   data)
        self._render_front(front_c, data)
        self._render_side(side_c,  data)

        top_r   = top_c.render_rows()
        front_r = front_c.render_rows()
        side_r  = side_c.render_rows()

        def title(label, color):
            pad = (W - len(label)) // 2
            return color + " " * pad + label + Colors.RESET

        gap   = " " * G
        lines = []
        lines.append(
            f"  {title('── TOP VIEW ──', Colors.CYAN)}"
            f"{gap}{title('── FRONT VIEW ──', Colors.GREEN)}"
            f"{gap}{title('── SIDE VIEW ──', Colors.YELLOW)}"
        )

        for i in range(H):
            t = top_r[i]   if i < len(top_r)   else " " * W
            f = front_r[i] if i < len(front_r) else " " * W
            s = side_r[i]  if i < len(side_r)  else " " * W
            lines.append(f"  {t}{gap}{f}{gap}{s}")

        lines.append("")
        return lines

    # ------------------------------------------------------------------ #
    #  TOP VIEW  ─  Yaw / heading                                         #
    # ------------------------------------------------------------------ #

    def _render_top(self, c: Canvas, data):
        W, H  = self.PANEL_W, self.PANEL_H
        cx, cy = W // 2, H // 2
        yaw   = data.yaw
        roll  = data.roll

        c.box(0, 0, W, H, Colors.CYAN)

        # Compass labels
        R = 8
        for label, deg in [("N", 0), ("E", 90), ("S", 180), ("W", 270)]:
            active = abs((deg - yaw + 360) % 360) < 25 or abs((deg - yaw + 360) % 360) > 335
            col = Colors.WHITE if active else Colors.DIM
            c.circle_point(cx, cy, R + 1, deg, label, col)

        # Ring ticks
        for deg in range(0, 360, 45):
            c.circle_point(cx, cy, R - 1, deg, "·", Colors.DIM)

        # Drone body rotated by yaw
        self._draw_top_drone(c, cx, cy, yaw, roll)

        # Heading readout
        hdg = f"HDG {int(yaw):03d}°"
        c.text(cx - len(hdg) // 2, H - 2, hdg, Colors.CYAN)

    def _draw_top_drone(self, c: Canvas, cx, cy, yaw, roll):
        arm_angles = [
            (yaw - 45) % 360,
            (yaw + 45) % 360,
            (yaw + 135) % 360,
            (yaw - 135) % 360,
        ]
        colors = [Colors.GREEN, Colors.GREEN, Colors.RED, Colors.RED]

        for ang, col in zip(arm_angles, colors):
            # Arm: two intermediate points + motor
            for r in (2, 3):
                c.circle_point(cx, cy, r, ang, "╌", Colors.WHITE)
            c.circle_point(cx, cy, 4, ang, "◉", col)

        # Forward indicator
        c.circle_point(cx, cy, 2, yaw, "▲", Colors.WHITE)

        # Body
        c.put(cx, cy, "✛", Colors.CYAN)

        # Roll lean dot
        if abs(roll) > 8:
            lean_ang = (yaw + 90) % 360 if roll > 0 else (yaw - 90) % 360
            c.circle_point(cx, cy, 1, lean_ang, "·", Colors.YELLOW)

    # ------------------------------------------------------------------ #
    #  FRONT VIEW  ─  Roll / bank                                         #
    # ------------------------------------------------------------------ #

    def _render_front(self, c: Canvas, data):
        W, H  = self.PANEL_W, self.PANEL_H
        cx, cy = W // 2, H // 2
        roll  = data.roll

        c.box(0, 0, W, H, Colors.GREEN)

        # Horizon
        c.hline(2, cy, W - 4, "·", Colors.DIM)
        c.text(2, cy - 1, "sky", Colors.DIM)
        c.text(2, cy + 1, "gnd", Colors.DIM)

        # Drone frame tilted by roll
        self._draw_front_drone(c, cx, cy, roll)

        # Roll arc
        self._draw_roll_arc(c, cx, cy, roll)

        # Readout
        sign  = "+" if roll >= 0 else ""
        label = f"ROLL {sign}{roll:.1f}\u00b0"
        c.text(cx - len(label) // 2, H - 2, label, Colors.GREEN)

    def _draw_front_drone(self, c: Canvas, cx, cy, roll):
        arm_len = 7
        rad     = math.radians(roll)
        cos_r, sin_r = math.cos(rad), math.sin(rad)

        # Left / right motor positions
        lx = int(round(cx - arm_len * 0.55 * cos_r))
        ly = int(round(cy + arm_len * 0.50 * sin_r))
        rx = int(round(cx + arm_len * 0.55 * cos_r))
        ry = int(round(cy - arm_len * 0.50 * sin_r))

        # Arm line (5 steps)
        for s in range(6):
            t  = s / 5
            ax = int(round(lx + t * (rx - lx)))
            ay = int(round(ly + t * (ry - ly)))
            c.put(ax, ay, "─", Colors.WHITE)

        # Motors
        l_col = Colors.RED   if roll < -10 else (Colors.YELLOW if roll < 0  else Colors.GREEN)
        r_col = Colors.GREEN if roll < -10 else (Colors.YELLOW if roll > 0  else Colors.RED)
        c.put(lx, ly, "◎", l_col)
        c.put(rx, ry, "◎", r_col)

        # Body
        c.put(cx - 1, cy, "[", Colors.CYAN)
        c.put(cx,     cy, "■", Colors.CYAN)
        c.put(cx + 1, cy, "]", Colors.CYAN)

        # Landing gear
        c.put(cx - 1, cy + 1, "╱", Colors.WHITE)
        c.put(cx + 1, cy + 1, "╲", Colors.WHITE)
        c.put(cx - 2, cy + 2, "▔", Colors.WHITE)
        c.put(cx + 2, cy + 2, "▔", Colors.WHITE)

    def _draw_roll_arc(self, c: Canvas, cx, cy, roll):
        if abs(roll) < 2:
            return
        R  = 6
        sign = 1 if roll > 0 else -1
        steps = max(4, abs(int(roll)) // 4)
        for i in range(steps + 1):
            ang = -90 + sign * i * (abs(roll) / steps)
            ax  = int(round(cx + R * 0.55 * math.cos(math.radians(ang))))
            ay  = int(round(cy + R * 0.50 * math.sin(math.radians(ang))))
            c.put(ax, ay, "·", Colors.GREEN)
        # Arrowhead
        ang_end = -90 + roll
        ax = int(round(cx + R * 0.55 * math.cos(math.radians(ang_end))))
        ay = int(round(cy + R * 0.50 * math.sin(math.radians(ang_end))))
        c.put(ax, ay, "►" if roll > 0 else "◄", Colors.GREEN)

    # ------------------------------------------------------------------ #
    #  SIDE VIEW  ─  Pitch / nose attitude                                #
    # ------------------------------------------------------------------ #

    def _render_side(self, c: Canvas, data):
        W, H  = self.PANEL_W, self.PANEL_H
        cx, cy = W // 2, H // 2
        pitch = data.pitch

        c.box(0, 0, W, H, Colors.YELLOW)

        # Horizon
        c.hline(2, cy, W - 4, "·", Colors.DIM)
        c.text(2, cy - 1, "sky", Colors.DIM)
        c.text(2, cy + 1, "gnd", Colors.DIM)

        # Drone side silhouette
        self._draw_side_drone(c, cx, cy, pitch)

        # Pitch arc
        self._draw_pitch_arc(c, cx, cy, pitch)

        # Velocity vector
        self._draw_velocity_vector(c, cx, cy, pitch)

        # Readout
        sign  = "+" if pitch >= 0 else ""
        label = f"PITCH {sign}{pitch:.1f}\u00b0"
        c.text(cx - len(label) // 2, H - 2, label, Colors.YELLOW)

    def _draw_side_drone(self, c: Canvas, cx, cy, pitch):
        arm_len = 7
        rad     = math.radians(pitch)
        cos_p, sin_p = math.cos(rad), math.sin(rad)

        # Nose (right) and tail (left) tips
        nx = int(round(cx + arm_len * 0.55 * cos_p))
        ny = int(round(cy - arm_len * 0.50 * sin_p))
        tx = int(round(cx - arm_len * 0.55 * cos_p))
        ty = int(round(cy + arm_len * 0.50 * sin_p))

        # Arm
        for s in range(7):
            t  = s / 6
            ax = int(round(tx + t * (nx - tx)))
            ay = int(round(ty + t * (ny - ty)))
            c.put(ax, ay, "─", Colors.WHITE)

        # Rotors
        n_col = Colors.GREEN if pitch > 5  else (Colors.YELLOW if pitch < -5 else Colors.WHITE)
        t_col = Colors.RED   if pitch > 5  else (Colors.YELLOW if pitch < -5 else Colors.WHITE)
        c.put(nx, ny, "◎", n_col)
        c.put(tx, ty, "◎", t_col)

        # Body
        c.put(cx - 1, cy, "[", Colors.CYAN)
        c.put(cx,     cy, "■", Colors.CYAN)
        c.put(cx + 1, cy, "]", Colors.CYAN)

        # Camera dot (on nose side)
        cam_x = int(round(cx + 2.5 * 0.55 * cos_p))
        cam_y = int(round(cy - 2.5 * 0.50 * sin_p))
        c.put(cam_x, cam_y, "●", Colors.WHITE)

        # Landing gear
        c.put(cx - 1, cy + 1, "╲", Colors.WHITE)
        c.put(cx + 1, cy + 1, "╱", Colors.WHITE)
        c.put(cx - 1, cy + 2, "▔", Colors.WHITE)
        c.put(cx + 1, cy + 2, "▔", Colors.WHITE)

    def _draw_pitch_arc(self, c: Canvas, cx, cy, pitch):
        if abs(pitch) < 2:
            return
        R    = 6
        sign = 1 if pitch > 0 else -1
        steps = max(4, abs(int(pitch)) // 4)
        for i in range(steps + 1):
            ang = i * (abs(pitch) / steps) * sign
            ax  = int(round(cx + R * 0.55 * math.cos(math.radians(ang))))
            ay  = int(round(cy - R * 0.50 * math.sin(math.radians(ang))))
            c.put(ax, ay, "·", Colors.YELLOW)
        # Arrowhead
        ax = int(round(cx + R * 0.55 * math.cos(math.radians(pitch))))
        ay = int(round(cy - R * 0.50 * math.sin(math.radians(pitch))))
        c.put(ax, ay, "▲" if pitch > 0 else "▼", Colors.YELLOW)

    def _draw_velocity_vector(self, c: Canvas, cx, cy, pitch):
        if abs(pitch) < 1:
            c.put(cx + 5, cy, "→", Colors.GREEN)
            return
        rad = math.radians(pitch)
        vx  = int(round(cx + 5 * 0.55 * math.cos(rad)))
        vy  = int(round(cy - 5 * 0.50 * math.sin(rad)))
        arrow = "↗" if pitch > 5 else ("↘" if pitch < -5 else "→")
        c.put(vx, vy, arrow, Colors.GREEN)

    # ------------------------------------------------------------------ #
    #  Attitude bars                                                       #
    # ------------------------------------------------------------------ #

    def _attitude_bars(self, data) -> list:
        lines = [f"{Colors.BOLD}  ATTITUDE{Colors.RESET}"]
        lines.append(self._bar("ROLL ", data.roll,  data.roll / 180, "°", -180, 180, Colors.GREEN))
        lines.append(self._bar("PITCH", data.pitch, data.pitch / 90, "°", -90,  90,  Colors.YELLOW))
        lines.append(self._bar("YAW  ", data.yaw,   data.yaw / 360,  "°",  0,   360, Colors.CYAN))
        thrust = min(max(int((data.az / 9.81) * 5), 0), 10)
        tbar   = ("▓" * thrust).ljust(10, "░")
        lines.append(f"  THRUST [{Colors.GREEN}{tbar}{Colors.RESET}] az={data.az:+.2f} m/s²")
        lines.append("")
        return lines

    def _bar(self, label, value, norm, unit, lo, hi, color):
        W    = self.BAR_W
        half = W // 2
        if lo < 0:
            fill = min(int(abs(norm) * half), half)
            if norm >= 0:
                bar = " " * half + "│" + "█" * fill + "░" * (half - fill)
            else:
                bar = " " * (half - fill) + "█" * fill + "│" + "░" * half
        else:
            fill = min(int(norm * W), W)
            bar  = "█" * fill + "░" * (W - fill)
        val_str = f"{value:+7.1f}{unit}" if lo < 0 else f"{value:6.1f}{unit}"
        return f"  {Colors.BOLD}{label}{Colors.RESET} [{color}{bar}{Colors.RESET}] {val_str}"

    # ------------------------------------------------------------------ #
    #  Sensor readout                                                      #
    # ------------------------------------------------------------------ #

    def _sensor_section(self, data) -> list:
        lines = [f"{Colors.BOLD}  RAW SENSOR DATA{Colors.RESET}"]
        lines.append(
            f"  ACCEL  ax={Colors.WHITE}{data.ax:+7.3f}{Colors.RESET} m/s²  "
            f"ay={Colors.WHITE}{data.ay:+7.3f}{Colors.RESET} m/s²  "
            f"az={Colors.WHITE}{data.az:+7.3f}{Colors.RESET} m/s²"
        )
        lines.append(
            f"  GYRO   gx={Colors.MAGENTA}{data.gx:+7.2f}{Colors.RESET} °/s  "
            f"gy={Colors.MAGENTA}{data.gy:+7.2f}{Colors.RESET} °/s  "
            f"gz={Colors.MAGENTA}{data.gz:+7.2f}{Colors.RESET} °/s"
        )
        lines.append(f"  TEMP   {Colors.YELLOW}{data.temp:.1f} °C{Colors.RESET}")
        lines.append("")
        return lines

    # ------------------------------------------------------------------ #
    #  Helpers                                                             #
    # ------------------------------------------------------------------ #

    def _clear(self):
        print("\033[2J\033[H", end="")

    def _term_width(self):
        return shutil.get_terminal_size(fallback=(120, 36)).columns