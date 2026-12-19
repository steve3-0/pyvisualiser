"""
Real-time instrumentation and performance telemetry engine for pyvisualiser.
Fork-free design: safe to query from concurrent web server threads without deadlocking.
"""
import os
import sys
import time
import glob
import psutil


class TelemetryEngine:
    def __init__(self, sample_window: int = 60):
        self.sample_window = sample_window
        self._loop_times = []
        self._audio_times = []
        self._draw_times = []
        self._render_times = []
        self._fps_samples = []
        self._dropped_frames = 0
        self._total_frames = 0
        self._start_time = time.time()

        self._thermal_path = "/sys/class/thermal/thermal_zone0/temp"
        self._has_thermal = os.path.exists(self._thermal_path)
        self._is_linux = sys.platform.startswith("linux")

        # Cache hwmon path to avoid disk traversal on every poll
        self._hwmon_alarm_path = None
        if self._is_linux:
            for p in glob.glob("/sys/class/hwmon/hwmon*/in0_lcrit_alarm"):
                if os.path.exists(p):
                    self._hwmon_alarm_path = p
                    break

    def record_frame(self, audio_ms: float, draw_ms: float, render_ms: float, target_fps: float, current_fps: float):
        loop_ms = audio_ms + draw_ms + render_ms
        self._total_frames += 1

        budget_ms = 1000.0 / max(1.0, target_fps)
        if loop_ms > budget_ms * 1.15:
            self._dropped_frames += self._calc_dropped_count(loop_ms, budget_ms)

        self._push(self._loop_times, loop_ms)
        self._push(self._audio_times, audio_ms)
        self._push(self._draw_times, draw_ms)
        self._push(self._render_times, render_ms)
        self._push(self._fps_samples, current_fps)

    def _push(self, lst: list, val: float):
        lst.append(val)
        if len(lst) > self.sample_window:
            lst.pop(0)

    def _calc_dropped_count(self, loop_ms: float, budget_ms: float) -> int:
        return max(1, int(loop_ms // budget_ms) - 1)

    def get_temperature(self) -> float:
        if self._has_thermal:
            try:
                with open(self._thermal_path, "r") as f:
                    return float(f.read().strip()) / 1000.0
            except Exception:
                pass

        try:
            temps = psutil.sensors_temperatures()
            if temps:
                for entries in temps.values():
                    if entries:
                        return float(entries[0].current)
        except Exception:
            pass
        return 0.0

    def get_system_uptime(self) -> int:
        """Returns seconds since OS hardware boot without forking."""
        try:
            return int(time.time() - psutil.boot_time())
        except Exception:
            return int(time.time() - self._start_time)

    def get_undervoltage_count(self) -> int:
        """Reads hardware PMIC low-voltage status directly from sysfs (zero fork)."""
        if not self._is_linux or not self._hwmon_alarm_path:
            return 0
        try:
            with open(self._hwmon_alarm_path, "r") as f:
                return int(f.read().strip())
        except Exception:
            return 0

    def get_metrics(self) -> dict:
        def avg(lst):
            return sum(lst) / max(1, len(lst))

        return {
            "fps": round(avg(self._fps_samples), 1),
            "avg_loop_ms": round(avg(self._loop_times), 2),
            "audio_ms": round(avg(self._audio_times), 2),
            "draw_ms": round(avg(self._draw_times), 2),
            "render_ms": round(avg(self._render_times), 2),
            "dropped_frames": self._dropped_frames,
            "total_frames": self._total_frames,
            "cpu_percent": round(psutil.cpu_percent(interval=None), 1),
            "ram_percent": round(psutil.virtual_memory().percent, 1),
            "temp_c": round(self.get_temperature(), 1),
            "uptime_sec": int(time.time() - self._start_time),
            "system_uptime_sec": self.get_system_uptime(),
            "undervoltage_count": self.get_undervoltage_count(),
        }

    def print_console_report(self):
        m = self.get_metrics()
        uptime_h = m['system_uptime_sec'] // 3600
        uptime_m = (m['system_uptime_sec'] % 3600) // 60
        uptime_s = m['system_uptime_sec'] % 60

        print("\n" + "═" * 55)
        print("          PYVISUALISER HARDWARE & DSP TELEMETRY")
        print("═" * 55)
        print(f"  Frame Cadence       : {m['fps']} FPS (Target Budget)")
        print(f"  Average Loop Time   : {m['avg_loop_ms']} ms (Audio: {m['audio_ms']}ms | Draw: {m['draw_ms']}ms | Render: {m['render_ms']}ms)")
        print(f"  Frame Drops         : {m['dropped_frames']} / {m['total_frames']} total frames")
        print(f"  SoC Temperature     : {m['temp_c']} °C")
        print(f"  CPU / RAM Load      : {m['cpu_percent']}% CPU | {m['ram_percent']}% RAM")
        print(f"  System Uptime       : {uptime_h}h {uptime_m}m {uptime_s}s (App: {m['uptime_sec']}s)")
        print(f"  Low Voltage Alarm   : {m['undervoltage_count']}")
        print("═" * 55 + "\n")