#!/usr/bin/env python3
"""Independent visual acceptance runner (real GL renderer, synthetic inputs).

Run from the repository root:
    python tools/visual_acceptance.py --list
    python tools/visual_acceptance.py --group all
    python tools/visual_acceptance.py --group meters --group spectrum

Use LEFT/RIGHT to change screen and SPACE to exit. UP/DOWN are left available
for profile navigation, although this runner registers a single acceptance
profile. Capture screenshots manually; the JSON manifest records the exact
screen title and class corresponding to each suggested filename.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
TESTS = ROOT / "tests"
for path in (str(ROOT), str(SRC), str(TESTS)):
    if path not in sys.path:
        sys.path.insert(0, path)

from visual_acceptance.screens import VISUAL_ACCEPTANCE_SCREENS
from tools.visual_acceptance_support import build_inventory

GROUPS = {
    "geometry": ("VA01GeometryScreen", "VA12StressAndBoundaryScreen"),
    "typography": ("VA02TypographyScreen", "VA10MetadataLayoutScreen"),
    "colour": ("VA03ColourPaletteScreen",),
    "backgrounds": ("VA04BackgroundsScreen", "VA05OutlineAndGlowScreen"),
    "meters": ("VA06AnalogueMetersScreen", "VA07DigitalMetersScreen"),
    "spectrum": ("VA08SpectrumScreen", "VA09WaveformScreen"),
    "composite": ("VA11CompositeScreen", "VA14ArtworkFallbackScreen"),
    "progress": ("VA13ProgressScreen",),
    "shaders": ("VA15ShaderScreen",),
    "all": tuple(cls.__name__ for cls in VISUAL_ACCEPTANCE_SCREENS),
}


class SyntheticAudioProcessor:
    """Stable audio values: no microphone, loopback device or timing dependency."""
    def __init__(self, events, device=None):
        import numpy as np
        self.events = events
        self.rate = 44100
        self.fft_size = 4096
        self.bin_bandwidth = self.rate / self.fft_size
        self.floor_db = 72.0
        self.dyn_scale = 112.0
        self.vu = {"left": 0.62, "right": 0.78, "mono": 0.70}
        self.peak = {"left": 0.72, "right": 0.84, "mono": 0.78}
        self.bass = 0.55
        self.treble = 0.42
        self.bpm = 96.0
        self.is_silent = False
        self.trigger_detected = []
        t = np.arange(4096, dtype=np.float32) / self.rate
        left = (np.sin(2 * math.pi * 110 * t) * 11000 + np.sin(2 * math.pi * 880 * t) * 3500).astype(np.int16)
        right = (np.sin(2 * math.pi * 165 * t) * 9000 + np.sin(2 * math.pi * 1320 * t) * 5000).astype(np.int16)
        self.samples = {"left": left, "right": right, "mono": ((left.astype(np.int32) + right.astype(np.int32)) // 2).astype(np.int16)}
        bins = np.linspace(0.001, 0.8, self.fft_size // 2 + 1, dtype=np.float32)
        self.bins = {"left": bins, "right": np.flip(bins).copy(), "mono": bins}
        self._analysis = {"beat": False, "bpm": self.bpm, "centroid": 0.42, "kurtosis": 1.8, "flux": 0.16, "volume": 0.68}

    def start_capture(self): pass
    def stop_capture(self): pass
    def is_audio_available(self): return False
    def process(self): pass
    def get_analysis(self): return dict(self._analysis)


class SyntheticMediaEndpoint:
    """Fixed metadata snapshot; deliberately no Roon connection or callback thread."""
    def __init__(self, events, maxwh=None, target_name=None):
        self.events = events
        self.track = "Nocturne in E-flat major, Op. 9 No. 2"
        self.artist = "Frédéric Chopin — Sample Performance"
        self.album = "Piano Works | Reference Recording"
        self.duration = 268.0
        self.elapsed = 91.0
        self.playing = True
        self.album_art = None
        self.artist_art = None
    def metadata_stop(self): pass


class NullWebControlServer:
    """The visual test is local and keyboard-driven; no LAN port is opened."""
    def __init__(self, *args, **kwargs): pass
    def start(self): pass
    def stop(self): pass


def parse_args():
    parser = argparse.ArgumentParser(description="Independent pyvisualiser visual acceptance suite")
    parser.add_argument("--group", action="append", choices=sorted(GROUPS), help="Screen family; repeat to combine")
    parser.add_argument("--class", dest="classes", nargs="+", help="Exact screen class names")
    parser.add_argument("--list", action="store_true", help="List tests without opening a display")
    parser.add_argument("--gfx", choices=("gl", "mac_cpu"), default="gl", help="Graphics backend; default is production GL")
    parser.add_argument("--manifest", default="artifacts/visual_acceptance.json", help="JSON screenshot manifest path")
    return parser.parse_args()


def select_screens(args):
    by_name = {cls.__name__: cls for cls in VISUAL_ACCEPTANCE_SCREENS}
    if args.classes:
        missing = [name for name in args.classes if name not in by_name]
        if missing:
            raise SystemExit("Unknown screen class(es): " + ", ".join(missing))
        names = args.classes
    else:
        groups = args.group or ["all"]
        names = []
        for group in groups:
            names.extend(GROUPS[group])
    unique = list(dict.fromkeys(names))
    return tuple(by_name[name] for name in unique)


def main():
    args = parse_args()
    selected = select_screens(args)
    print("VISUAL ACCEPTANCE INVENTORY")
    for index, cls in enumerate(selected, 1):
        # Class-level title is deliberately a property on an instance; use a
        # harmless uninitialised instance because title must not depend on init.
        title = cls.title.__get__(object.__new__(cls), cls) if isinstance(getattr(cls, "title", None), property) else cls.__name__
        print(f"{index:02d}. {cls.__name__} | {title}")
    if args.list:
        return 0

    import numpy  # noqa: F401 - fail early with a clear dependency error
    from pyvisualiser.core import screenhandler
    from pyvisualiser.core.profile import ProfileManager, VisualiserProfile

    # Keep the actual ScreenController and graphics driver, but replace external
    # inputs. This isolates rendering from Roon/network/audio-device variability.
    screenhandler.AudioProcessor = SyntheticAudioProcessor
    screenhandler.RoonEndpoint = SyntheticMediaEndpoint
    screenhandler.WebControlServer = NullWebControlServer
    screenhandler.ScreenSaver = None

    profile = VisualiserProfile(
        name="VisualAcceptance",
        target_resolution=(1280, 400),
        fullscreen=False,
        fps_limit=60,
        clear_color=(0.008, 0.012, 0.02, 1.0),
        active_theme_name="hifi",
        screens=list(selected),
    )
    ProfileManager.set_active(profile)

    controller = None
    completed = False
    try:
        controller = screenhandler.ScreenController(selected, hw_platform={"gfx": args.gfx, "loopback": "synthetic", "roon_zone": "disabled"})
        inventory = build_inventory(controller, selected)
        manifest_path = (ROOT / args.manifest).resolve()
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest = {
            "suite": "pyvisualiser-independent-visual-acceptance",
            "profile": profile.name,
            "resolution": list(profile.target_resolution),
            "graphics_backend": args.gfx,
            "inputs": "synthetic deterministic audio; fixed metadata; no Roon/network/audio capture",
            "created_unix": time.time(),
            "screens": [
                {"index": i + 1, **entry, "suggested_screenshot": f"{i + 1:02d}_{entry['class']}.png"}
                for i, entry in enumerate(inventory)
            ],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"\nManifest: {manifest_path}")
        print(f"Screens instantiated: {len(inventory)} / {len(selected)}")
        print("Use LEFT/RIGHT to navigate; SPACE to exit. Capture screenshots using the manifest filenames.")
        print("Each live window caption contains the screen title and Python class name.")
        controller.run()
        completed = True
        return 0
    finally:
        # ScreenController.run() performs the normal exit event and platform
        # shutdown itself. Avoid calling stop() twice after a normal exit.
        if controller is not None and not completed:
            controller.stop()


if __name__ == "__main__":
    raise SystemExit(main())
