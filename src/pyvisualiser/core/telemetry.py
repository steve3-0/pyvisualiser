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
    def __init__(self, sample_window: int = 600):
        self.sample_window = max(1, int(sample_window))
        self._loop_times = []
        self._audio_times = []
        self._draw_times = []
        self._render_times = []
        self._fps_samples = []
        self._over_budget_samples = []
        self._over_budget_frames = 0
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
        over_budget = loop_ms > budget_ms
        if over_budget:
            self._over_budget_frames += 1
        self._push(self._over_budget_samples, int(over_budget))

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

    @staticmethod
    def _percentile(values: list, percentile: float) -> float:
        """Return a linearly interpolated percentile; empty samples yield 0."""
        if not values:
            return 0.0
        ordered = sorted(values)
        position = (len(ordered) - 1) * min(100.0, max(0.0, percentile)) / 100.0
        lower = int(position)
        upper = min(lower + 1, len(ordered) - 1)
        fraction = position - lower
        return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction

    def get_metrics(self) -> dict:
        def avg(lst):
            return sum(lst) / max(1, len(lst))

        process_rss_mb = 0.0
        try:
            process_rss_mb = psutil.Process(os.getpid()).memory_info().rss / (1024.0 * 1024.0)
        except Exception:
            pass

        return {
            "fps": round(avg(self._fps_samples), 1),
            "avg_loop_ms": round(avg(self._loop_times), 2),
            "audio_ms": round(avg(self._audio_times), 2),
            "draw_ms": round(avg(self._draw_times), 2),
            "render_ms": round(avg(self._render_times), 2),
            "loop_p50_ms": round(self._percentile(self._loop_times, 50), 2),
            "loop_p95_ms": round(self._percentile(self._loop_times, 95), 2),
            "loop_p99_ms": round(self._percentile(self._loop_times, 99), 2),
            "loop_max_ms": round(max(self._loop_times, default=0.0), 2),
            "audio_p95_ms": round(self._percentile(self._audio_times, 95), 2),
            "draw_p95_ms": round(self._percentile(self._draw_times, 95), 2),
            "render_p95_ms": round(self._percentile(self._render_times, 95), 2),
            "sample_count": len(self._loop_times),
            "over_budget_frames": self._over_budget_frames,
            "window_over_budget_frames": sum(self._over_budget_samples),
            "dropped_frames": self._dropped_frames,
            "total_frames": self._total_frames,
            "cpu_percent": round(psutil.cpu_percent(interval=None), 1),
            "ram_percent": round(psutil.virtual_memory().percent, 1),
            "process_rss_mb": round(process_rss_mb, 1),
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
        print(f"  Loop P50/P95/P99    : {m['loop_p50_ms']} / {m['loop_p95_ms']} / {m['loop_p99_ms']} ms (max {m['loop_max_ms']} ms)")
        print(f"  P95 Audio/Draw/Render: {m['audio_p95_ms']} / {m['draw_p95_ms']} / {m['render_p95_ms']} ms")
        print(f"  Samples / Over Budget: {m['sample_count']} / {m['window_over_budget_frames']} (window); {m['over_budget_frames']} total")
        print(f"  Estimated Frame Drops: {m['dropped_frames']} / {m['total_frames']} total frames")
        print(f"  SoC Temperature     : {m['temp_c']} °C")
        print(f"  CPU / RAM Load      : {m['cpu_percent']}% CPU | {m['ram_percent']}% system RAM | {m['process_rss_mb']} MB process RSS")
        print(f"  System Uptime       : {uptime_h}h {uptime_m}m {uptime_s}s (App: {m['uptime_sec']}s)")
        print(f"  Low Voltage Alarm   : {m['undervoltage_count']}")
        print("═" * 55 + "\n")