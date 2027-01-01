#!/usr/bin/env python3
"""Extended state-matrix runner built on the existing production runner.

Examples:
    python tools/visual_acceptance_advanced.py --list
    python tools/visual_acceptance_advanced.py --group states
    python tools/visual_acceptance_advanced.py --group state-meters --group state-spectrum
    python tools/visual_acceptance_advanced.py --group all
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / "src"), str(ROOT / "tests")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from tools import visual_acceptance as base
from visual_acceptance_advanced.screens import ADVANCED_VISUAL_ACCEPTANCE_SCREENS

advanced = {cls.__name__: cls for cls in ADVANCED_VISUAL_ACCEPTANCE_SCREENS}
base.VISUAL_ACCEPTANCE_SCREENS = base.VISUAL_ACCEPTANCE_SCREENS + ADVANCED_VISUAL_ACCEPTANCE_SCREENS
base.GROUPS.update({
    "state-meters": ("VA16MeterStateMatrix",),
    "state-spectrum": ("VA17SpectrumStateMatrix",),
    "state-waveform": ("VA18WaveformStateMatrix",),
    "state-progress": ("VA19ProgressStateMatrix",),
    "state-metadata": ("VA20MetadataStateMatrix",),
    "states": tuple(advanced),
    "all": base.GROUPS["all"] + tuple(advanced),
})

if __name__ == "__main__":
    raise SystemExit(base.main())
